import scrapy


class NewsItem(scrapy.Item):
    ticker = scrapy.Field()
    headline = scrapy.Field()
    published = scrapy.Field()   # ISO-8601 UTC
    source = scrapy.Field()
    url = scrapy.Field()
    query = scrapy.Field()
    scraped_at = scrapy.Field()
    hash = scrapy.Field()        # set by the pipeline, used for dedupe
