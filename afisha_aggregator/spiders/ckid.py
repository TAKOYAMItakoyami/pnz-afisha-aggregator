import scrapy

from afisha_aggregator.constants import (
    CKID_AFISHA_URL,
    CKID_DOMAIN,
    ONCLICK_TICKET_URL_RE,
    TICKET_NOTE_AT_BOX_OFFICE,
    TICKET_NOTE_BUY,
    VENUE_CKID,
)
from afisha_aggregator.items import AfishaAggregatorItem
from afisha_aggregator.utils import (
    extract_age_rating,
    join_text_parts,
    split_date_time,
)


class CkidSpider(scrapy.Spider):
    name = "ckid"
    allowed_domains = [CKID_DOMAIN]

    async def start(self):
        yield scrapy.Request(CKID_AFISHA_URL, callback=self.parse_afisha)

    def parse_afisha(self, response):
        """Собирает ссылки на события со страницы афиши."""
        for link in response.css(
            "div.page-news-all > div.col-md-4 h2 > a::attr(href)"
        ).getall():
            yield response.follow(link, callback=self.parse_event)

    def parse_event(self, response):
        """Парсит страницу отдельного события."""
        # 1. Название
        title = response.css("div.page-afiha h1::text").get(default="").strip()
        # 2. Дата и время
        date_time_text = (
            response.css("div.page-afiha h2::text").get(default="").strip()
        )
        date_text, time_text = split_date_time(date_time_text)
        # 3. Описание
        desc_parts = response.css("div.page-afiha .col-md-12 p::text").getall()
        description = join_text_parts(desc_parts)
        # 4. Возрастной рейтинг (поиск в описании)
        age_rating, description = extract_age_rating(description)
        # 5. Билеты
        ticket_url = None
        ticket_note = TICKET_NOTE_AT_BOX_OFFICE
        button_onclick = response.css(
            "div.page-afiha button::attr(onclick)"
        ).get()
        if button_onclick:
            match_url = ONCLICK_TICKET_URL_RE.search(button_onclick)
            if match_url:
                ticket_url = match_url.group(1)
                ticket_note = TICKET_NOTE_BUY
        yield AfishaAggregatorItem(
            venue=VENUE_CKID,
            title=title,
            date=date_text,
            time=time_text,
            price=None,  # На этом сайте цена в intickets (вне возможности scrapy)
            age_rating=age_rating,
            description=description,
            ticket_url=ticket_url,
            ticket_note=ticket_note,
            url=response.url,
        )
