import scrapy


class PenzakoncertSpider(scrapy.Spider):
    name = "penzakoncert"
    allowed_domains = ["penzakoncert.ru"]
    start_urls = ["https://penzakoncert.ru"]

    def parse(self, response):
        pass
