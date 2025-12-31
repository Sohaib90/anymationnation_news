# 🎬 ANYMATIONNATION NEWS — Animation Industry News Aggregator

A self-hosted news aggregator specifically curated for the animation industry. Stay updated on indie animation, stop motion, 2D/3D animation, motion design, and everything in between.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

## ✨ Features

- **Automated Scraping**: Fetches news twice daily (8 AM & 8 PM UTC) + every 2 hours
- **Multiple Sources**: Aggregates from 13+ animation industry sources
- **Smart Deduplication**: No duplicate articles using URL hashing
- **Categories**: Industry news, motion design, community, careers, 3D animation, academic
- **Read/Star Tracking**: Mark articles as read, star favorites
- **Search**: Full-text search across titles and summaries
- **Date Filtering**: Filter articles by specific date
- **Responsive UI**: Modern glassmorphism design that works on desktop and mobile
- **Docker Ready**: One-command deployment with data persistence
- **RESTful API**: Complete API for programmatic access

## 📡 News Sources

| Source | Category | Website |
|--------|----------|---------|
| Cartoon Brew | Industry News | [cartoonbrew.com](https://www.cartoonbrew.com) |
| Animation World Network | Industry News | [awn.com](https://www.awn.com) |
| Animation Magazine | Industry News | [animationmagazine.net](https://www.animationmagazine.net) |
| Skwigly | Industry News | [skwigly.co.uk](https://www.skwigly.co.uk) |
| Stop Motion Magazine | Industry News | [stopmotionmagazine.com](https://stopmotionmagazine.com) |
| Animation World | Industry News | [animationworld.net](https://www.animationworld.net) |
| European Animation Journal | Industry News | [europeananimationjournal.com](https://www.europeananimationjournal.com) |
| Motionographer | Motion Design | [motionographer.com](https://motionographer.com) |
| Stash Media | Motion Design | [stashmedia.tv](https://www.stashmedia.tv) |
| Reddit r/animation | Community | [reddit.com/r/animation](https://www.reddit.com/r/animation) |
| Reddit r/animationcareer | Careers | [reddit.com/r/animationcareer](https://www.reddit.com/r/animationcareer) |
| Reddit r/blender | 3D Animation | [reddit.com/r/blender](https://www.reddit.com/r/blender) |
| Reddit r/MotionDesign | Motion Design | [reddit.com/r/MotionDesign](https://www.reddit.com/r/MotionDesign) |
| Animation Studies | Academic | [animationstudies.org](https://blog.animationstudies.org) |

## 📋 Prerequisites

Before running the application, ensure you have:

- **Python 3.11+** (for local development)
- **Docker** and **Docker Compose** (for containerized deployment)
- **Internet connection** (for fetching RSS feeds)
- **Port 8000** available (or change the port in configuration)
- **~100MB disk space** (for database and dependencies)

### System Requirements

**Minimum:**
- 512MB RAM
- 1 CPU core
- 100MB disk space

**Recommended:**
- 1GB RAM
- 2 CPU cores
- 500MB disk space (for growing article database)

**Note:** The application is lightweight and can run on most modern systems, including Raspberry Pi and small VPS instances.

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

This is the easiest way to get started. Docker Compose handles building, running, and data persistence automatically.

```bash
# Clone or download the project
git clone <repository-url>
cd anymationnation_news

# Build and run in detached mode
docker-compose up -d

# View logs (optional)
docker-compose logs -f

# Open in browser
# On macOS/Linux:
open http://localhost:8000
# On Windows:
start http://localhost:8000
# Or manually navigate to: http://localhost:8000
```

**Stopping the application:**
```bash
docker-compose down
```

**Stopping and removing data volumes:**
```bash
docker-compose down -v
```

### Option 2: Docker Build (Manual)

If you prefer to build and run Docker manually:

```bash
# Build the image
docker build -t animation-news .

# Run the container with volume for data persistence
docker run -d \
  --name animation-news \
  -p 8000:8000 \
  -v animation_data:/app/data \
  --restart unless-stopped \
  animation-news

# View logs
docker logs -f animation-news

# Stop the container
docker stop animation-news

# Remove the container (data persists in volume)
docker rm animation-news
```

### Option 3: Local Development

For development or if you prefer running without Docker:

```bash
# Navigate to project directory
cd anymationnation_news

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create data directory (if it doesn't exist)
mkdir -p app/data

# Run the application
# From project root:
cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or from project root (if you adjust paths):
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Note:** When running locally, the database will be created at `app/data/news.db`. Make sure the `app/data` directory exists and is writable.

**Access the application:**
- Web UI: http://localhost:8000
- API Docs: http://localhost:8000/docs (FastAPI automatic documentation)
- Alternative API Docs: http://localhost:8000/redoc

## 📖 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web UI |
| `/api/articles` | GET | List articles (with filters) |
| `/api/categories` | GET | List categories with counts |
| `/api/sources` | GET | List sources with counts |
| `/api/stats` | GET | Aggregation statistics |
| `/api/refresh` | POST | Manually trigger feed refresh |
| `/api/articles/{id}/read` | POST | Mark article as read |
| `/api/articles/{id}/star` | POST | Toggle star on article |

### Query Parameters for `/api/articles`

- `category` - Filter by category (e.g., `industry_news`, `motion_design`, `community`, `careers`, `3d_animation`, `academic`)
- `source` - Filter by source name (exact match)
- `unread_only` - Show only unread articles (`true`/`false`)
- `starred_only` - Show only starred articles (`true`/`false`)
- `search` - Search in title and summary (case-insensitive partial match)
- `date` - Filter by specific date (format: `YYYY-MM-DD`)
- `limit` - Number of results (default: 50, max: 200)
- `offset` - Pagination offset (for pagination)

**Example API calls:**
```bash
# Get all articles
curl http://localhost:8000/api/articles

# Get unread articles from a specific category
curl "http://localhost:8000/api/articles?category=industry_news&unread_only=true"

# Search for articles
curl "http://localhost:8000/api/articles?search=blender"

# Get articles from a specific date
curl "http://localhost:8000/api/articles?date=2024-01-15"

# Get starred articles with pagination
curl "http://localhost:8000/api/articles?starred_only=true&limit=20&offset=0"
```

## 💾 Data Persistence

The application uses SQLite for data storage. All articles, read status, starred articles, and scrape logs are stored in the database.

**Database Location:**
- **Docker**: `/app/data/news.db` (persisted via Docker volume)
- **Local**: `app/data/news.db` (relative to project root)

**Database Schema:**
- `articles` table: Stores all scraped articles with metadata
- `scrape_logs` table: Tracks scraping activity and errors

**Backing up data:**
```bash
# Docker
docker cp animation-news-scraper:/app/data/news.db ./backup_news.db

# Local
cp app/data/news.db backup_news.db
```

**Resetting the database:**
Simply delete the `news.db` file and restart the application. It will be recreated automatically.

## ⚙️ Configuration

### Adding New Sources

Edit the `RSS_FEEDS` list in `app/main.py`:

```python
RSS_FEEDS = [
    {
        "url": "https://example.com/feed.xml",
        "name": "Example Source",
        "category": "industry_news",  # Options: industry_news, motion_design, community, careers, 3d_animation, academic
        "website": "https://example.com"  # Optional: website URL for the source
    },
    # ... more feeds
]
```

After adding a source, restart the application. The new source will be included in the next scheduled refresh, or you can manually trigger a refresh via the UI or API.

### Changing Refresh Schedule

Modify the scheduler in `app/main.py` within the `lifespan` function:

```python
# Twice daily at specific hours (UTC)
scheduler.add_job(refresh_all_feeds, 'cron', hour='8,20', id='scheduled_refresh')

# Every N hours
scheduler.add_job(refresh_all_feeds, 'interval', hours=2, id='interval_refresh')

# Daily at a specific time
scheduler.add_job(refresh_all_feeds, 'cron', hour=9, minute=0)

# Every 30 minutes
scheduler.add_job(refresh_all_feeds, 'interval', minutes=30)
```

**Note:** The scheduler uses UTC time by default. Adjust the timezone in your Docker container if needed.

### Changing Port

**Docker Compose:**
Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:8000"  # Change 8080 to your desired port
```

**Docker Run:**
```bash
docker run -d -p 8080:8000 ...  # Change 8080 to your desired port
```

**Local Development:**
```bash
uvicorn main:app --reload --port 8080  # Change 8080 to your desired port
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  ANYMATIONNATION NEWS                        │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   FastAPI   │◄──►│   SQLite    │◄──►│  APScheduler│     │
│  │   Server    │    │   Database  │    │   (Cron)    │     │
│  │  (REST API) │    │  (Articles) │    │  (Auto Sync)│     │
│  └──────┬──────┘    └─────────────┘    └──────┬──────┘     │
│         │                                      │            │
│         ▼                                      ▼            │
│  ┌─────────────┐                      ┌─────────────┐      │
│  │   Static    │                      │  RSS Feed   │      │
│  │   Frontend  │                      │   Fetcher   │      │
│  │  (HTML/JS)  │                      │ (Concurrent)│      │
│  └─────────────┘                      └─────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

- **Backend**: FastAPI (Python web framework)
- **Database**: SQLite (lightweight, file-based)
- **Scheduler**: APScheduler (async task scheduling)
- **HTTP Client**: httpx (async HTTP requests)
- **Feed Parser**: feedparser (RSS/Atom parsing)
- **HTML Parser**: BeautifulSoup4 (summary cleaning)
- **Frontend**: Vanilla JavaScript (no framework dependencies)
- **Server**: Uvicorn (ASGI server)

### Dependencies

Key Python packages (see `requirements.txt` for full list):
- `fastapi==0.109.2` - Web framework
- `uvicorn[standard]==0.27.1` - ASGI server
- `httpx==0.26.0` - Async HTTP client
- `feedparser==6.0.11` - RSS/Atom feed parser
- `beautifulsoup4==4.12.3` - HTML parsing
- `apscheduler==3.10.4` - Task scheduling
- `pydantic==2.6.1` - Data validation
- `lxml==5.1.0` - XML/HTML parser backend

## 🔧 How It Works

1. **Initialization**: On startup, the application:
   - Creates the SQLite database and tables if they don't exist
   - Starts the APScheduler for automated feed refreshing
   - Performs an initial feed refresh to populate articles

2. **Feed Scraping**: The scheduler runs:
   - Twice daily at 8 AM and 8 PM UTC
   - Every 2 hours for more frequent updates
   - All feeds are fetched concurrently for efficiency

3. **Article Processing**:
   - Each article URL is hashed (MD5) for deduplication
   - Only new articles (not in database) are saved
   - Articles include: title, URL, source, category, summary, published date

4. **User Interaction**:
   - Articles can be marked as read/unread
   - Articles can be starred/unstarred
   - All state is persisted in the database

## 🛠️ Development

### Project Structure

```
anymationnation_news/
├── app/
│   ├── main.py              # FastAPI app, scraping logic, API endpoints
│   ├── static/
│   │   └── index.html       # Frontend UI (single-page application)
│   └── data/                # Created at runtime
│       └── news.db          # SQLite database (created automatically)
├── Dockerfile               # Docker image configuration
├── docker-compose.yml       # Docker Compose configuration
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

### Running Tests

```bash
# Install test dependencies
pip install pytest httpx

# Run tests (if test files exist)
pytest

# Run with coverage
pytest --cov=app
```

### Development Mode

For local development with auto-reload:

```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run with auto-reload (watches for file changes)
cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 🐛 Troubleshooting

### Common Issues

**1. Port already in use**
```bash
# Check what's using port 8000
# On macOS/Linux:
lsof -i :8000
# On Windows:
netstat -ano | findstr :8000

# Change the port in docker-compose.yml or use a different port
```

**2. Database permission errors (local development)**
```bash
# Ensure the data directory exists and is writable
mkdir -p app/data
chmod 755 app/data  # On macOS/Linux
```

**3. No articles appearing**
- Check if feeds are being scraped: Look at the application logs
- Manually trigger a refresh: Click "Refresh" button in UI or call `/api/refresh`
- Check if RSS feeds are accessible: Some feeds may be temporarily unavailable
- Verify internet connection

**4. Docker container won't start**
```bash
# Check container logs
docker-compose logs

# Check if container is running
docker ps -a

# Restart the container
docker-compose restart
```

**5. Feed scraping errors**
- Some RSS feeds may be temporarily down
- Check logs for specific error messages
- The application continues to work even if some feeds fail
- Failed feeds are logged in the `scrape_logs` table

**6. Articles not updating**
- The scheduler runs on UTC time. Check if it's the right time
- Manually trigger a refresh via the UI or API
- Check scheduler logs in the application output

**7. Database locked errors**
- This usually happens if multiple instances are running
- Ensure only one instance of the application is running
- If using Docker, ensure only one container is running

### Viewing Logs

**Docker Compose:**
```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View logs for specific service
docker-compose logs animation-news
```

**Docker:**
```bash
# View logs
docker logs animation-news

# Follow logs
docker logs -f animation-news
```

**Local Development:**
Logs are printed to the console where you ran `uvicorn`.

## 📱 Using the Application

### First Run

1. **Start the application** using one of the methods above
2. **Wait for initial scrape** - On first run, the application will fetch articles from all sources (this may take 30-60 seconds)
3. **Access the web UI** at http://localhost:8000
4. **Browse articles** - Use the sidebar to filter by category, source, or view (all/unread/starred)
5. **Search** - Use the search box to find specific articles
6. **Mark as read** - Click on an article to open it and mark it as read
7. **Star articles** - Click the star icon to favorite articles

### Features Overview

- **Sidebar Filters**: Filter by category, source, or view (all/unread/starred)
- **Search**: Real-time search across article titles and summaries
- **Date Filter**: Filter articles by specific publication date
- **Read Tracking**: Articles are automatically marked as read when clicked
- **Star System**: Star articles to save them for later
- **Statistics**: View total articles, unread count, and articles from last 24 hours
- **Manual Refresh**: Click "Refresh" to manually trigger a feed update

### API Access

The application provides a RESTful API that can be accessed programmatically:

- **Interactive API Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **API Base URL**: http://localhost:8000/api

## 🔮 Future Enhancements

Potential features for future versions:

- [ ] Email digest (daily/weekly summary)
- [ ] Webhook notifications (Discord, Slack, Telegram)
- [ ] Custom RSS feed output
- [ ] Article tagging/labels
- [ ] Reading time estimates
- [ ] Twitter/X integration
- [ ] YouTube channel feeds
- [ ] Studio blog RSS discovery
- [ ] AI-powered article summarization
- [ ] Enhanced duplicate detection across sources
- [ ] Export articles (JSON, CSV)
- [ ] User authentication and personal feeds
- [ ] Dark/light theme toggle
- [ ] Keyboard shortcuts

## 📝 License

MIT License - Feel free to modify and self-host!

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Add new RSS feed sources
- Improve documentation
- Submit pull requests

## 📞 Support

If you encounter any issues:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the application logs
3. Ensure all prerequisites are met
4. Check that RSS feeds are accessible

---

Built with ❤️ for the animation community
