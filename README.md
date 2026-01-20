# BMW Press Club Web Crawler

A web crawler built with Scrapy to extract articles and press releases from the BMW Press Club website.

## Features

- **Comprehensive crawling**: Crawls all available articles from https://www.press.bmwgroup.com/global/article
- **Full content extraction**: Extracts complete article text from `#article-text` div
- **Photo URL extraction**: Collects photo URLs from articles (filters out logos/icons)
- **Deduplication**: Automatically skips duplicate articles (normalizes URLs to remove query parameters)
- **Individual file storage**: Saves each article as a separate `.txt` file
- **Automatic pagination**: Handles pagination automatically until all pages are crawled
- **Rich metadata**: Extracts title, date, datetime, categories, type, description, and URL
- **Rate limiting**: Built-in delays to be respectful to the server
- **Error handling**: Robust error handling and logging

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Crawl All Available Articles

```bash
cd bmw_scraper
scrapy crawl bmw_articles -a max_pages=200000
```

This will crawl all available articles (up to 200,000 pages, effectively unlimited).

### Limit Pages (for testing)

```bash
cd bmw_scraper
scrapy crawl bmw_articles -a max_pages=5
```

### Using Convenience Script

```bash
python bmw_scraper/run_scrapy.py -a max_pages=5
```

## Project Structure

```
bmw_scraper/
├── bmw_scraper/
│   ├── spiders/
│   │   └── bmw_articles.py    # Main spider with deduplication
│   ├── items.py                # ArticleItem data structure
│   ├── pipelines.py           # SaveArticlePipeline for file output
│   └── settings.py            # Scrapy configuration
├── scrapy.cfg                  # Scrapy project configuration
└── run_scrapy.py              # Convenience runner script
```

## Output

The crawler saves each article as an individual text file in the `bmw_scraper/data/` directory:
- **File naming**: `NNNN_title.txt` where NNNN is a zero-padded sequential index
- **File contents**:
  - Article title (formatted header)
  - Type (Press Release, Press Kit, etc.)
  - Date and DateTime
  - Categories/Tags
  - Article URL (normalized, without query parameters)
  - Summary/Description from listing page
  - Full article content from detail page
  - Photo URLs (if available)

### Example Output Structure

```
================================================================================
Article Title
================================================================================

Type: Press Release
Date: Thu Jan 15 11:00:00 CET 2026
DateTime: 2026-01-15T11:00:00
Categories: BMW Motorrad, Press Release
URL: https://www.press.bmwgroup.com/global/article/detail/T0455010EN/...

--------------------------------------------------------------------------------

Summary:
--------------------------------------------------------------------------------
Article summary text...

Full Content:
--------------------------------------------------------------------------------
Complete article paragraphs...

Photos:
--------------------------------------------------------------------------------
1. https://www.press.bmwgroup.com/...
2. https://www.press.bmwgroup.com/...
```

## Configuration

Edit `bmw_scraper/bmw_scraper/settings.py` to customize:

- `DOWNLOAD_DELAY`: Delay between requests in seconds (default: 1)
- `RANDOMIZE_DOWNLOAD_DELAY`: Randomize delay by 0.5 seconds (default: 0.5)
- `CONCURRENT_REQUESTS`: Number of concurrent requests (default: 1 - be polite)
- `OUTPUT_DIR`: Directory to save files (default: 'data')
- `LOG_LEVEL`: Logging level (default: 'INFO')
- `USER_AGENT`: User agent string

## Spider Features

### Deduplication
The spider automatically prevents duplicate articles by:
- Normalizing URLs (removing query parameters like `?showMedia=photo`)
- Tracking seen URLs in memory
- Skipping articles that have already been processed

### Content Extraction
- **Listing page**: Extracts title, date, categories, description, type
- **Detail page**: Extracts full content from `div#article-text` with fallback selectors
- **Photos**: Extracts image URLs from article content, filters out logos/icons

### Pagination
- Automatically follows "next" page links
- Falls back to URL-based pagination (`?page=N`) if next link not found
- Continues until no more pages or max_pages limit reached

## Spider Arguments

- `max_pages`: Maximum number of pages to crawl (default: None = all pages)

Examples:
```bash
# Crawl all articles (recommended)
scrapy crawl bmw_articles -a max_pages=200000

# Test with 5 pages
scrapy crawl bmw_articles -a max_pages=5

# Crawl first 10 pages
scrapy crawl bmw_articles -a max_pages=10
```

## Data Storage

- **Location**: `bmw_scraper/data/` directory
- **Format**: Plain text files (`.txt`)
- **Naming**: Sequential numbering with sanitized article titles
- **Git**: The `data/` folder is ignored by git (see `.gitignore`)

## Monitoring Progress

While the crawler is running, you can monitor progress:

```bash
# Check article count
ls -1 bmw_scraper/data/*.txt | wc -l

# Watch live progress (if running with logging)
tail -f /tmp/scrapy_all.log | grep "Saved article"

# Check if still running
ps aux | grep "scrapy crawl" | grep -v grep
```

## Development

### Key Components

1. **Spider** (`bmw_scraper/spiders/bmw_articles.py`):
   - `parse()`: Handles listing pages and pagination
   - `parse_article()`: Extracts full content from detail pages
   - Deduplication logic using `seen_urls` set

2. **Pipeline** (`bmw_scraper/pipelines.py`):
   - `SaveArticlePipeline`: Formats and saves articles as text files
   - Handles filename sanitization
   - Creates output directory if needed

3. **Items** (`bmw_scraper/items.py`):
   - `ArticleItem`: Defines article data structure
   - Fields: title, url, date, datetime, categories, description, type, full_content, photo_urls

### Content Extraction Strategy

The spider uses a targeted approach:
1. Primary: `div#article-text` (most reliable)
2. Fallback: `div[class*="article-text"]`
3. Fallback: `div[class*="serif"]`

This ensures high-quality content extraction even if the site structure changes slightly.

## Notes

- The crawler respects rate limits (1 second delay by default)
- Duplicate articles are automatically skipped
- URLs are normalized to remove tracking parameters
- All articles are saved with full content, not just summaries

## License

MIT
