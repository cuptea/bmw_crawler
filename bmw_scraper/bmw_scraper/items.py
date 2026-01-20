import scrapy


class ArticleItem(scrapy.Item):
    """Article item structure"""
    title = scrapy.Field()
    url = scrapy.Field()
    date = scrapy.Field()
    datetime = scrapy.Field()
    categories = scrapy.Field()
    description = scrapy.Field()
    type = scrapy.Field()
    full_content = scrapy.Field()
    photo_urls = scrapy.Field()
