# Scrapy settings for bmw_scraper project

BOT_NAME = 'bmw_scraper'

SPIDER_MODULES = ['bmw_scraper.spiders']
NEWSPIDER_MODULE = 'bmw_scraper.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Configure delays
DOWNLOAD_DELAY = 1
RANDOMIZE_DOWNLOAD_DELAY = 0.5

# Concurrent requests
CONCURRENT_REQUESTS = 1  # Be polite to the server

# User agent
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'

# Pipelines
ITEM_PIPELINES = {
    'bmw_scraper.pipelines.SaveArticlePipeline': 300,
}

# Output directory
OUTPUT_DIR = 'data'

# Logging
LOG_LEVEL = 'INFO'
