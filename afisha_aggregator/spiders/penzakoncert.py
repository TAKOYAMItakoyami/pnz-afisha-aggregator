import re
import scrapy
from afisha_aggregator.items import AfishaAggregatorItem


class PenzakoncertSpider(scrapy.Spider):
    name = "penzakoncert"

    async def start(self):
        yield scrapy.Request(
            "https://penzakoncert.ru/afisha",
            callback=self.parse_afisha
        )

    def parse_afisha(self, response):
        """Собирает ссылки на события со страницы афиши."""
        for link in response.css(
            'div.align-items-center div.col-md-3 > a::attr(href)'
        ).getall():
            yield response.follow(link, callback=self.parse_event)

    def parse_event(self, response):
        """Парсит страницу отдельного события."""
        # 1. Название
        title = response.css('h2.display-4::text').get(default='').strip()
        # 2. Дата и время
        date_time_text = response.css('h3.mb-0::text').get(default='').strip()
        date_text = date_time_text
        time_text = ""
        if " в " in date_time_text:
            parts = date_time_text.split(" в ")
            date_text = parts[0].strip()
            time_text = parts[1].strip()
        # 3. Описание
        desc_parts = response.css('article.PageEventAnons ::text').getall()
        description = " ".join([p.strip() for p in desc_parts if p.strip()])
        # 4. Возрастной рейтинг
        age_rating = None
        match = re.search(r'\b(\d{1,2}\+)', description)
        if match:
            age_rating = match.group(1)
            description = description.replace(age_rating, "").strip()
        # 5. Ссылка на покупку билета, цена и особые пометки
        ticket_url = response.css('a.btn-outline-primary::attr(href)').get()
        price_text = None  # На этом сайте цена в intickets (вне возможности scrapy)
        if ticket_url:
            ticket_note = "Купить билет"
        else:
            free_entry_text = response.css('div.row span.h3.text-primary::text').get()
            if free_entry_text and "свободный" in free_entry_text.lower():
                ticket_note = "Вход свободный"
                price_text = "0"
            else:
                ticket_note = "Уточняйте на сайте"
        yield AfishaAggregatorItem(
            venue="Пензаконцерт",
            title=title,
            date=date_text,
            time=time_text,
            price=price_text,
            age_rating=age_rating,
            description=description,
            ticket_url=ticket_url,
            ticket_note=ticket_note,
            url=response.url
        )
