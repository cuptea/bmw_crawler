import scrapy
from bmw_scraper.items import ArticleItem
from urllib.parse import urljoin, urlparse


class BMWArticleSpider(scrapy.Spider):
    name = "bmw_articles"
    allowed_domains = ["press.bmwgroup.com"]
    start_urls = ["https://www.press.bmwgroup.com/global/article"]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 1,
        'RANDOMIZE_DOWNLOAD_DELAY': 0.5,
        'CONCURRENT_REQUESTS': 1,  # Be polite
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    def __init__(self, max_pages=None, *args, **kwargs):
        super(BMWArticleSpider, self).__init__(*args, **kwargs)
        self.max_pages = int(max_pages) if max_pages else None
        self.current_page = 1
        self.seen_urls = set()  # Track URLs to avoid duplicates
    
    def parse(self, response):
        """Parse article listing page"""
        # Extract article links
        articles = response.css('article')
        
        for article in articles:
            # Extract basic info from listing
            link = article.css('a::attr(href)').get()
            if not link:
                continue
            
            article_url = urljoin(response.url, link)
            
            # Normalize URL (remove query parameters that don't affect content)
            # Remove showMedia and other tracking parameters
            normalized_url = article_url.split('?')[0] if '?' in article_url else article_url
            
            # Skip if we've already seen this URL
            if normalized_url in self.seen_urls:
                self.logger.debug(f"Skipping duplicate URL: {normalized_url}")
                continue
            
            # Mark URL as seen
            self.seen_urls.add(normalized_url)
            
            # Extract metadata from listing
            title = article.css('a::text').get(default='').strip()
            if not title:
                # Try finding title in h1, h2, h3, or strong tags
                title = (article.css('h1::text').get() or 
                        article.css('h2::text').get() or 
                        article.css('h3::text').get() or 
                        article.css('strong::text').get() or '').strip()
            
            date = article.css('time::text').get() or article.css('[class*="date"]::text').get()
            datetime_attr = article.css('time::attr(datetime)').get()
            description = article.css('p::text').get(default='').strip()
            
            # Extract categories/tags
            categories = article.css('[class*="tag"]::text, [class*="category"]::text').getall()
            categories = [c.strip() for c in categories if c.strip()]
            
            # Extract article type
            article_type = article.css('[class*="type"]::text').get()
            
            # Follow link to get full content
            yield response.follow(
                article_url,
                callback=self.parse_article,
                meta={
                    'title': title,
                    'date': date,
                    'datetime': datetime_attr,
                    'description': description,
                    'categories': categories,
                    'type': article_type
                }
            )
        
        # Handle pagination
        if self.max_pages is None or self.current_page < self.max_pages:
            # Try to find next page link
            next_page = response.css('a[class*="next"]::attr(href)').get()
            
            # If no next link found, try URL-based pagination
            if not next_page:
                # Check if there are more articles (if we got articles, try next page)
                if articles and len(articles) > 0:
                    self.current_page += 1
                    next_url = f"{self.start_urls[0]}?page={self.current_page}"
                    yield response.follow(next_url, callback=self.parse)
            else:
                self.current_page += 1
                yield response.follow(next_page, callback=self.parse)
    
    def parse_article(self, response):
        """Parse individual article page"""
        # Get metadata from listing page
        title = response.meta.get('title', '')
        date = response.meta.get('date', '')
        datetime_attr = response.meta.get('datetime', '')
        description = response.meta.get('description', '')
        categories = response.meta.get('categories', [])
        article_type = response.meta.get('type', '')
        
        # Fallback: extract title from detail page if not found
        if not title:
            title = response.css('h1::text').get(default='').strip()
        
        # Extract full content from article-text div
        content_div = response.css('div#article-text')
        if not content_div:
            # Fallback: try other selectors
            content_div = response.css('div[class*="article-text"]')
        if not content_div:
            content_div = response.css('div[class*="serif"]')
        
        paragraphs = []
        if content_div:
            # Extract paragraphs, filtering out empty ones
            paragraphs = content_div.css('p::text').getall()
            paragraphs = [p.strip() for p in paragraphs if p.strip() and len(p.strip()) > 5]
        
        full_content = '\n\n'.join(paragraphs) if paragraphs else ''
        
        # Extract photo URLs with multiple attribute checks
        photo_urls = set()
        if content_div:
            for img in content_div.css('img'):
                # Try multiple src attributes
                src = (img.css('::attr(src)').get() or 
                       img.css('::attr(data-src)').get() or 
                       img.css('::attr(data-lazy-src)').get() or
                       img.css('::attr(data-original)').get())
                
                if src:
                    url = urljoin(response.url, src)
                    # Check if it's a real photo
                    is_photo = (any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp', '.gif']) or
                               any(keyword in url.lower() for keyword in ['photo', 'image', 'media', 'gallery']))
                    
                    # Filter out logos/icons
                    skip_patterns = ['logo', 'icon', 'sprite', 'button', 'arrow', 'chevron',
                                    'social', 'share', 'bmw-group.png', 'bmw-mini-rr.png']
                    
                    if is_photo and not any(skip in url.lower() for skip in skip_patterns):
                        photo_urls.add(url)
                
                # Check data attributes for high-res images
                for attr in ['data-src', 'data-url', 'data-image', 'data-photo']:
                    url = img.css(f'::attr({attr})').get()
                    if url:
                        if not url.startswith('http'):
                            url = urljoin(response.url, url)
                        if url.startswith('http') and any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                            if not any(skip in url.lower() for skip in ['logo', 'icon', 'sprite']):
                                photo_urls.add(url)
        
        # Normalize the response URL as well (remove query params)
        parsed_response = urlparse(response.url)
        normalized_response_url = f"{parsed_response.scheme}://{parsed_response.netloc}{parsed_response.path}"
        
        yield ArticleItem(
            title=title or 'Untitled',
            url=normalized_response_url,  # Use normalized URL without query params
            date=date,
            datetime=datetime_attr,
            categories=categories,
            description=description,
            type=article_type,
            full_content=full_content,
            photo_urls=list(photo_urls)
        )
