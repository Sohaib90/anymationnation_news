"""
Animation Industry News Aggregator
A FastAPI-based news scraper for the animation industry
"""

import asyncio
import hashlib
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Optional
import logging

import feedparser
import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# RSS Feed Sources for Animation Industry
RSS_FEEDS = [
    {
        "url": "https://www.cartoonbrew.com/feed",
        "name": "Cartoon Brew",
        "category": "industry_news",
        "website": "https://www.cartoonbrew.com"
    },
    {
        "url": "https://www.awn.com/rss.xml",
        "name": "Animation World Network",
        "category": "industry_news",
        "website": "https://www.awn.com"
    },
    {
        "url": "https://motionographer.com/feed/",
        "name": "Motionographer",
        "category": "motion_design",
        "website": "https://motionographer.com"
    },
    {
        "url": "https://www.animationmagazine.net/feed/",
        "name": "Animation Magazine",
        "category": "industry_news",
        "website": "https://www.animationmagazine.net"
    },
    {
        "url": "https://www.reddit.com/r/animation/.rss",
        "name": "Reddit r/animation",
        "category": "community",
        "website": "https://www.reddit.com/r/animation"
    },
    {
        "url": "https://www.reddit.com/r/animationcareer/.rss",
        "name": "Reddit r/animationcareer",
        "category": "careers",
        "website": "https://www.reddit.com/r/animationcareer"
    },
    {
        "url": "https://www.reddit.com/r/blender/.rss",
        "name": "Reddit r/blender",
        "category": "3d_animation",
        "website": "https://www.reddit.com/r/blender"
    },
    {
        "url": "https://www.reddit.com/r/MotionDesign/.rss",
        "name": "Reddit r/MotionDesign",
        "category": "motion_design",
        "website": "https://www.reddit.com/r/MotionDesign"
    },
    {
        "url": "https://www.skwigly.co.uk/feed/",
        "name": "Skwigly",
        "category": "industry_news",
        "website": "https://www.skwigly.co.uk"
    },
    {
        "url": "https://blog.animationstudies.org/?feed=rss2",
        "name": "Animation Studies",
        "category": "academic",
        "website": "https://blog.animationstudies.org"
    },
    {
        "url": "https://stopmotionmagazine.com/feed/",
        "name": "Stop Motion Magazine",
        "category": "industry_news",
        "website": "https://stopmotionmagazine.com"
    },
    {
        "url": "https://www.animationworld.net/feed/",
        "name": "Animation World",
        "category": "industry_news",
        "website": "https://www.animationworld.net"
    },
    {
        "url": "https://europeananimationjournal.com/feed/",
        "name": "European Animation Journal",
        "category": "industry_news",
        "website": "https://www.europeananimationjournal.com"
    },
    {
        "url": "https://www.stashmedia.tv/feed/",
        "name": "Stash Media",
        "category": "motion_design",
        "website": "https://www.stashmedia.tv"
    },
]

# Create a mapping of source names to website URLs
SOURCE_WEBSITES = {feed["name"]: feed["website"] for feed in RSS_FEEDS}

# Database setup
DATABASE_PATH = "/app/data/news.db"


def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the SQLite database with required tables"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url_hash TEXT UNIQUE,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            source TEXT NOT NULL,
            category TEXT,
            summary TEXT,
            published_at TIMESTAMP,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_read INTEGER DEFAULT 0,
            is_starred INTEGER DEFAULT 0
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scrape_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            status TEXT NOT NULL,
            articles_count INTEGER DEFAULT 0,
            error_message TEXT,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_published ON articles(published_at DESC)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON articles(category)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_source ON articles(source)")
    
    # Migrate indie_animation to industry_news
    cursor.execute("UPDATE articles SET category = 'industry_news' WHERE category = 'indie_animation'")
    migrated = cursor.rowcount
    if migrated > 0:
        logger.info(f"Migrated {migrated} articles from indie_animation to industry_news")
    
    conn.commit()
    conn.close()
    logger.info("Database initialized")


def hash_url(url: str) -> str:
    """Create a hash of the URL for deduplication"""
    return hashlib.md5(url.encode()).hexdigest()


async def fetch_rss_feed(feed_config: dict) -> list[dict]:
    """Fetch and parse an RSS feed"""
    articles = []
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                feed_config["url"],
                headers={"User-Agent": "AnimationNewsAggregator/1.0"}
            )
            response.raise_for_status()
            
        feed = feedparser.parse(response.text)
        
        for entry in feed.entries:
            # Parse published date
            published = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                published = datetime(*entry.published_parsed[:6])
            elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                published = datetime(*entry.updated_parsed[:6])
            
            # Clean summary
            summary = ""
            if hasattr(entry, 'summary'):
                soup = BeautifulSoup(entry.summary, 'html.parser')
                summary = soup.get_text()[:500]
            
            articles.append({
                "title": entry.get('title', 'No Title'),
                "url": entry.get('link', ''),
                "source": feed_config["name"],
                "category": feed_config["category"],
                "summary": summary,
                "published_at": published,
            })
            
        logger.info(f"Fetched {len(articles)} articles from {feed_config['name']}")
        
    except Exception as e:
        logger.error(f"Error fetching {feed_config['name']}: {e}")
        
    return articles


async def fetch_feed_safe(feed_config: dict) -> tuple[dict, list[dict], str | None]:
    """
    Safely fetch a single feed with error handling.
    Returns: (feed_config, articles, error_message)
    """
    try:
        articles = await fetch_rss_feed(feed_config)
        return (feed_config, articles, None)
    except Exception as e:
        logger.error(f"Error fetching {feed_config['name']}: {e}")
        return (feed_config, [], str(e))


def save_articles(articles: list[dict]) -> int:
    """Save articles to database, returns count of new articles"""
    conn = get_db()
    cursor = conn.cursor()
    new_count = 0
    
    for article in articles:
        url_hash = hash_url(article["url"])
        
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO articles 
                (url_hash, title, url, source, category, summary, published_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                url_hash,
                article["title"],
                article["url"],
                article["source"],
                article["category"],
                article["summary"],
                article["published_at"]
            ))
            
            if cursor.rowcount > 0:
                new_count += 1
                
        except Exception as e:
            logger.error(f"Error saving article: {e}")
            
    conn.commit()
    conn.close()
    
    return new_count


def log_scrape(source: str, status: str, count: int = 0, error: str = None):
    """Log scraping activity"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scrape_logs (source, status, articles_count, error_message)
        VALUES (?, ?, ?, ?)
    """, (source, status, count, error))
    conn.commit()
    conn.close()


async def refresh_all_feeds():
    """Refresh all RSS feeds concurrently - called by scheduler"""
    logger.info("Starting parallel feed refresh...")
    total_new = 0
    
    # Create tasks for all feeds
    tasks = [fetch_feed_safe(feed_config) for feed_config in RSS_FEEDS]
    
    # Execute all tasks concurrently
    results = await asyncio.gather(*tasks, return_exceptions=False)
    
    # Process results
    for feed_config, articles, error in results:
        if error:
            log_scrape(feed_config["name"], "error", 0, error)
        else:
            new_count = save_articles(articles)
            total_new += new_count
            log_scrape(feed_config["name"], "success", new_count)
    
    logger.info(f"Parallel feed refresh complete. {total_new} new articles added.")
    return total_new


# Scheduler setup
scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    # Startup
    init_db()
    
    # Schedule twice-daily refreshes (8 AM and 8 PM)
    scheduler.add_job(refresh_all_feeds, 'cron', hour='8,20', id='scheduled_refresh')
    
    # Also run every 2 hours for more frequent updates during development
    scheduler.add_job(refresh_all_feeds, 'interval', hours=2, id='interval_refresh')
    
    scheduler.start()
    logger.info("Scheduler started")
    
    # Initial fetch on startup
    asyncio.create_task(refresh_all_feeds())
    
    yield
    
    # Shutdown
    scheduler.shutdown()
    logger.info("Scheduler stopped")


# FastAPI app
app = FastAPI(
    title="Animation News Aggregator",
    description="Stay updated on the animation industry",
    version="1.0.0",
    lifespan=lifespan
)


# Pydantic models
class Article(BaseModel):
    id: int
    title: str
    url: str
    source: str
    category: Optional[str]
    summary: Optional[str]
    published_at: Optional[datetime]
    scraped_at: datetime
    is_read: bool
    is_starred: bool


class RefreshResponse(BaseModel):
    status: str
    new_articles: int


# API Endpoints
@app.get("/api/articles", response_model=list[Article])
async def get_articles(
    category: Optional[str] = Query(None, description="Filter by category"),
    source: Optional[str] = Query(None, description="Filter by source"),
    unread_only: bool = Query(False, description="Show only unread articles"),
    starred_only: bool = Query(False, description="Show only starred articles"),
    search: Optional[str] = Query(None, description="Search in title and summary"),
    date: Optional[str] = Query(None, description="Filter by date (YYYY-MM-DD)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    """Get articles with optional filters"""
    conn = get_db()
    cursor = conn.cursor()
    
    query = "SELECT * FROM articles WHERE 1=1"
    params = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
        
    if source:
        query += " AND source = ?"
        params.append(source)
        
    if unread_only:
        query += " AND is_read = 0"
        
    if starred_only:
        query += " AND is_starred = 1"
        
    if search:
        query += " AND (title LIKE ? OR summary LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    
    if date:
        # Filter by date (match articles published on that specific date)
        # Date format: YYYY-MM-DD
        query += " AND DATE(published_at) = ?"
        params.append(date)
        
    query += " ORDER BY published_at DESC NULLS LAST LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [
        Article(
            id=row["id"],
            title=row["title"],
            url=row["url"],
            source=row["source"],
            category=row["category"],
            summary=row["summary"],
            published_at=datetime.fromisoformat(row["published_at"]) if row["published_at"] else None,
            scraped_at=datetime.fromisoformat(row["scraped_at"]),
            is_read=bool(row["is_read"]),
            is_starred=bool(row["is_starred"])
        )
        for row in rows
    ]


@app.get("/api/categories")
async def get_categories():
    """Get all available categories with counts"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT category, COUNT(*) as count 
        FROM articles 
        GROUP BY category 
        ORDER BY count DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [{"category": row["category"], "count": row["count"]} for row in rows]


@app.get("/api/sources")
async def get_sources():
    """Get all available sources with counts and website URLs"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT source, COUNT(*) as count 
        FROM articles 
        GROUP BY source 
        ORDER BY count DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "source": row["source"], 
            "count": row["count"],
            "website": SOURCE_WEBSITES.get(row["source"], "#")
        } 
        for row in rows
    ]


@app.post("/api/articles/{article_id}/read")
async def mark_as_read(article_id: int):
    """Mark an article as read"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE articles SET is_read = 1 WHERE id = ?", (article_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}


@app.post("/api/articles/{article_id}/star")
async def toggle_star(article_id: int):
    """Toggle star on an article"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE articles SET is_starred = NOT is_starred WHERE id = ?", (article_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}


@app.post("/api/refresh", response_model=RefreshResponse)
async def manual_refresh():
    """Manually trigger a feed refresh"""
    new_count = await refresh_all_feeds()
    return RefreshResponse(status="completed", new_articles=new_count)


@app.get("/api/stats")
async def get_stats():
    """Get aggregation statistics"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM articles")
    total = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM articles WHERE is_read = 0")
    unread = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM articles WHERE is_starred = 1")
    starred = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT COUNT(*) FROM articles 
        WHERE scraped_at > datetime('now', '-24 hours')
    """)
    last_24h = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT scraped_at FROM scrape_logs 
        ORDER BY scraped_at DESC LIMIT 1
    """)
    row = cursor.fetchone()
    last_refresh = row[0] if row else None
    
    conn.close()
    
    return {
        "total_articles": total,
        "unread_articles": unread,
        "starred_articles": starred,
        "articles_last_24h": last_24h,
        "last_refresh": last_refresh,
        "sources_count": len(RSS_FEEDS)
    }


# Serve static files and frontend
app.mount("/static", StaticFiles(directory="/app/static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main frontend"""
    return FileResponse("/app/static/index.html")
