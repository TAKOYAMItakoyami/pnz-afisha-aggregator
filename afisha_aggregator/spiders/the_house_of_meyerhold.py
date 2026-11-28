import scrapy

from afisha_aggregator.constants import (
    AGE_RATING_STRICT_RE,
    BUY_BUTTON_TEXT,
    MEYERHOLD_ARCHIVE_REPERTUAR_MARKER,
    MEYERHOLD_ARCHIVE_REPERTUAR_URL,
    MEYERHOLD_CURRENT_REPERTUAR_MARKER,
    MEYERHOLD_CURRENT_REPERTUAR_URL,
    MEYERHOLD_DOMAIN,
    MEYERHOLD_INTICKETS_URL,
    MEYERHOLD_SCHEDULE_URL,
    MEYERHOLD_TITLE_NOISE,
    MIN_EVENT_COLUMNS,
    PRICE_TICKETS_LABEL,
    TABLE_HEADER_ROWS,
    TICKET_NOTE_AT_BOX_OFFICE,
    TICKET_NOTE_BUY,
    UNKNOWN_TITLE_FALLBACK,
    VENUE_MEYERHOLD,
)
from afisha_aggregator.items import AfishaAggregatorItem


class TheHouseOfMeyerholdSpider(scrapy.Spider):
    name = "the_house_of_meyerhold"
    allowed_domains = [MEYERHOLD_DOMAIN]

    def __init__(self, *args, **kwargs):
        super(TheHouseOfMeyerholdSpider, self).__init__(*args, **kwargs)
        self.descriptions = {}
        self.pending_plays = 0  # Счетчик страниц спектаклей, которые качаются
        self.plays_pages_done = (
            False  # Флаг: закончились ли страницы спектаклей
        )
        self.schedule_url = MEYERHOLD_SCHEDULE_URL

    async def start(self):
        # Начало со страницы "Текущий репертуар"
        yield scrapy.Request(
            MEYERHOLD_CURRENT_REPERTUAR_URL,
            callback=self.parse_plays_pages_urls,
        )

    def parse_plays_pages_urls(self, response):
        """Собирает ссылки на спектакли и обрабатывает пагинацию."""
        # 1. Кнопки "ЧИТАТЬ ДАЛЕЕ" и переходы по ним
        for a in response.css("a.readmore-button"):
            url = a.css("::attr(href)").get()
            if url:
                self.pending_plays += 1
                yield response.follow(url, callback=self.parse_play)

        # 2. Поиск кнопки "СЛЕДУЮЩАЯ" (страница)
        next_page = response.css("a.next.page-numbers::attr(href)").get()
        if next_page:
            yield response.follow(
                next_page, callback=self.parse_plays_pages_urls
            )
        else:
            # Если страницы закончились, переключение на архивные спектакли
            if MEYERHOLD_CURRENT_REPERTUAR_MARKER in response.url:
                yield scrapy.Request(
                    MEYERHOLD_ARCHIVE_REPERTUAR_URL,
                    callback=self.parse_plays_pages_urls,
                )
            # Если архивные закончились — флаг готовности
            elif MEYERHOLD_ARCHIVE_REPERTUAR_MARKER in response.url:
                self.plays_pages_done = True
                # Если все страницы спектаклей скачаны, запуск парсера расписания
                if self.pending_plays == 0:
                    yield scrapy.Request(
                        self.schedule_url, callback=self.parse_schedule
                    )

    def parse_play(self, response):
        """Парсит страницу отдельного спектакля, чтобы забрать описание."""
        title = response.css(".entry-title::text").get(default="").strip()
        desc_parts = response.css(".entry-content ::text").getall()
        desc = " ".join(
            [
                p.strip()
                for p in desc_parts
                if p.strip()
                if p.strip() != BUY_BUTTON_TEXT
            ]
        )
        if title and desc:
            self.descriptions[title] = desc
        self.pending_plays -= 1
        # Запуск парсера расписания, если все страницы спектаклей скачаны
        if self.plays_pages_done and self.pending_plays == 0:
            yield scrapy.Request(
                self.schedule_url, callback=self.parse_schedule
            )

    def parse_schedule(self, response):
        """Запускает парсинг строк таблицы расписания."""
        table_rows = response.css("table tbody tr")
        for row in table_rows[TABLE_HEADER_ROWS:]:
            tds = row.css("td")
            if len(tds) < MIN_EVENT_COLUMNS:
                continue
            yield self._parse_row(tds, response.url)

    def _parse_row(self, tds, url):
        """
        Собирает информацию по спектаклю из ячеек строки расписания,
        добавляет описание, если оно есть на сайте.
        """

        title_text = self._parse_title(tds[2])
        ticket_url, ticket_note = self._parse_tickets(tds[4])

        return AfishaAggregatorItem(
            venue=VENUE_MEYERHOLD,
            title=title_text,
            date=self._collect_text(tds[0]),
            time=self._collect_text(tds[1]),
            price=self._collect_text(tds[4])
            .replace(PRICE_TICKETS_LABEL, "")
            .strip(),
            age_rating=self._parse_age_rating(tds[2]),
            description=self._find_description(title_text),
            ticket_url=ticket_url,
            ticket_note=ticket_note,
            url=url,
        )

    def _collect_text(self, td):
        """Склеивает непустые текстовые узлы ячейки через пробел."""
        return " ".join(
            [t.strip() for t in td.css("::text").getall() if t.strip()]
        )

    def _parse_age_rating(self, td):
        """Находит возрастной рейтинг вида '6+'."""
        for part in td.css("::text").getall():
            part = part.strip()
            if AGE_RATING_STRICT_RE.match(part):
                return part
        return None

    def _parse_title(self, td):
        """Извлекает название спектакля из h1/strong."""
        title_parts = td.css(
            "h1 ::text, h1::text, strong ::text, strong::text"
        ).getall()
        clean_title_parts = [
            p.strip()
            for p in title_parts
            if p.strip() and p.strip() not in MEYERHOLD_TITLE_NOISE
        ]
        # Название не нашлось - страховка
        return " ".join(clean_title_parts) or UNKNOWN_TITLE_FALLBACK

    def _parse_tickets(self, td):
        """Определяет ссылку на билеты и примечание к ней."""
        ticket_url = td.css("a::attr(href)").get()
        if ticket_url == MEYERHOLD_INTICKETS_URL:
            return ticket_url, TICKET_NOTE_BUY
        return None, TICKET_NOTE_AT_BOX_OFFICE

    def _find_description(self, title_text):
        """
        Ищет описание в словаре описаний по точному названию,
        затем по вхождению.
        """

        description = self.descriptions.get(title_text)
        if description:
            return description
        clean_title = title_text.lower()
        for key, desc in self.descriptions.items():
            clean_key = key.lower()
            if clean_key in clean_title or clean_title in clean_key:
                return desc
        return None
