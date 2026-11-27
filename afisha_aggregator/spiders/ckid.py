import re

import scrapy

from afisha_aggregator.items import AfishaAggregatorItem
from afisha_aggregator.constants import CKID_BASE_URL


class CkidSpider(scrapy.Spider):
    name = "ckid"
    allowed_domains = ["xn----8sbkfkcn2aq9d.xn--p1ai"]

    async def start(self):
        yield scrapy.Request(
            f"{CKID_BASE_URL}афиша/",
            callback=self.parse_afisha
        )

    def parse_afisha(self, response):
        """Собирает ссылки на события со страницы афиши."""
        for link in response.css(
            'div.page-news-all > div.col-md-4 h2 > a::attr(href)'
        ).getall():
            yield response.follow(link, callback=self.parse_event)

    def parse_event(self, response):
        """Парсит страницу отдельного события."""
        # 1. Название
        title = response.css('div.page-afiha h1::text').get(default='').strip()
        # 2. Дата и время
        date_time_text = response.css(
            'div.page-afiha h2::text'
        ).get(default='').strip()
        date_text = date_time_text
        time_text = ""
        if " в " in date_time_text:
            parts = date_time_text.split(" в ")
            date_text = parts[0].strip()
            time_text = parts[1].strip()
        # 3. Описание
        desc_parts = response.css('div.page-afiha .col-md-12 p::text').getall()
        description = " ".join([p.strip() for p in desc_parts if p.strip()])
        # 4. Возрастной рейтинг (поиск в описании)
        age_rating = None
        match = re.search(r'\b(\d{1,2}\+)', description)
        if match:
            age_rating = match.group(1)
            description = description.replace(age_rating, "").strip()
        # 5. Билеты
        ticket_url = None
        button_onclick = response.css(
            'div.page-afiha button::attr(onclick)'
        ).get()
        if button_onclick:
            match_url = re.search(r"window\.open\('([^']+)'\)", button_onclick)
            if match_url:
                ticket_url = match_url.group(1)
                ticket_note = "Купить билет"
        if not ticket_url:
            ticket_note = "Уточняйте в кассе"
        yield AfishaAggregatorItem(
            venue="Центр культуры и досуга",
            title=title,
            date=date_text,
            time=time_text,
            price=None,  # На этом сайте цена в intickets (вне возможности scrapy)
            age_rating=age_rating,
            description=description,
            ticket_url=ticket_url,
            ticket_note=ticket_note,
            url=response.url
        )
