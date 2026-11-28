import scrapy

from afisha_aggregator.constants import (
    FREE_ENTRY_KEYWORD,
    FREE_ENTRY_PRICE,
    PENZAKONCERT_AFISHA_URL,
    TICKET_NOTE_BUY,
    TICKET_NOTE_FREE_ENTRY,
    TICKET_NOTE_ON_SITE,
    VENUE_PENZAKONCERT,
)
from afisha_aggregator.items import AfishaAggregatorItem
from afisha_aggregator.utils import (
    extract_age_rating,
    join_text_parts,
    split_date_time,
)


class PenzakoncertSpider(scrapy.Spider):
    name = "penzakoncert"

    async def start(self):
        yield scrapy.Request(
            PENZAKONCERT_AFISHA_URL, callback=self.parse_afisha
        )

    def parse_afisha(self, response):
        """Собирает ссылки на события со страницы афиши."""
        for link in response.css(
            "div.align-items-center div.col-md-3 > a::attr(href)"
        ).getall():
            yield response.follow(link, callback=self.parse_event)

    def parse_event(self, response):
        """Парсит страницу отдельного события."""
        # 1. Название
        title = response.css("h2.display-4::text").get(default="").strip()
        # 2. Дата и время
        date_time_text = response.css("h3.mb-0::text").get(default="").strip()
        date_text, time_text = split_date_time(date_time_text)
        # 3. Описание
        desc_parts = response.css("article.PageEventAnons ::text").getall()
        description = join_text_parts(desc_parts)
        # 4. Возрастной рейтинг
        age_rating, description = extract_age_rating(description)
        # 5. Ссылка на покупку билета, цена и особые пометки
        ticket_url = response.css("a.btn-outline-primary::attr(href)").get()
        price_text = (
            None  # На этом сайте цена в intickets (вне возможности scrapy)
        )
        if ticket_url:
            ticket_note = TICKET_NOTE_BUY
        else:
            free_entry_text = response.css(
                "div.row span.h3.text-primary::text"
            ).get()
            if (
                free_entry_text
                and FREE_ENTRY_KEYWORD in free_entry_text.lower()
            ):
                ticket_note = TICKET_NOTE_FREE_ENTRY
                price_text = FREE_ENTRY_PRICE
            else:
                ticket_note = TICKET_NOTE_ON_SITE
        yield AfishaAggregatorItem(
            venue=VENUE_PENZAKONCERT,
            title=title,
            date=date_text,
            time=time_text,
            price=price_text,
            age_rating=age_rating,
            description=description,
            ticket_url=ticket_url,
            ticket_note=ticket_note,
            url=response.url,
        )
