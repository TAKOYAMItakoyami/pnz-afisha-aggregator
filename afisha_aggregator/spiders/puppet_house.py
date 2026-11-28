import scrapy

from afisha_aggregator.constants import (
    AGE_RATING_STRICT_RE,
    MIN_EVENT_COLUMNS,
    PUPPET_HOUSE_DOMAIN,
    PUPPET_HOUSE_REPERTUAR_URL,
    PUPPET_HOUSE_SCHEDULE_URL,
    PUPPET_HOUSE_TITLE_NOISE,
    SCHEDULE_MAIN_HEADING,
    TABLE_HEADER_ROWS,
    TICKET_NOTE_BUY,
    VENUE_PUPPET_HOUSE,
)
from afisha_aggregator.items import AfishaAggregatorItem


class PuppetHouseSpider(scrapy.Spider):
    name = "puppet_house"
    allowed_domains = [PUPPET_HOUSE_DOMAIN]

    async def start(self):
        yield scrapy.Request(
            PUPPET_HOUSE_REPERTUAR_URL, callback=self.parse_repertuar
        )

    def parse_repertuar(self, response):
        """Собирает словарь с описаниями спектаклей."""
        descriptions = {}
        for detail in response.css("details"):
            title = detail.css("summary::text").get(default="").strip()
            if not title:
                continue
            text_parts = (
                detail.css("table td ::text").getall()
                or detail.css(
                    "p ::text"
                ).getall()  # Описание спектакля Крошка Енот находится не в таблице!
            )
            clean_parts = [part.strip() for part in text_parts if part.strip()]
            description_text = " ".join(clean_parts)
            if description_text:
                descriptions[title] = description_text
        yield scrapy.Request(
            url=PUPPET_HOUSE_SCHEDULE_URL,
            callback=self.parse_schedule,
            meta={"descriptions": descriptions},
        )

    def parse_schedule(self, response):
        """Парсит расписание и обогащает его описаниями."""
        descriptions = response.meta.get("descriptions", {})
        # Перебор всех ПРЯМЫХ потомков контейнера с контентом (> *)
        elements = response.css("div.entry-content > *")
        current_month = ""
        for element in elements:
            # В заголовках название месяца (Ноябрь, Декабрь и т.д.)
            if element.root.tag == "h2":
                current_month = self._extract_month(element, current_month)
                continue
            # Для блока с таблицей мероприятий
            if element.root.tag == "figure":
                yield from self._parse_figure(
                    element, descriptions, current_month, response.url
                )

    def _extract_month(self, element, current_month):
        """Возвращает название месяца из заголовка или прежнее значение."""
        text = element.css("::text").get(default="").strip()
        # Отсекаем главный заголовок "Расписание спектаклей", если он есть
        if text and text != SCHEDULE_MAIN_HEADING:
            return text
        return current_month

    def _parse_figure(self, element, descriptions, current_month, url):
        """Парсит одну таблицу мероприятий."""
        rows = element.css("table tbody tr")
        for row in rows[TABLE_HEADER_ROWS:]:  # Пропуск строки с заголовками
            tds = row.css("td")
            if len(tds) < MIN_EVENT_COLUMNS:
                continue
            # 1. Дата
            date_text = tds[0].css("::text").get(default="").strip()
            # 2. Название и возраст
            title, age_rating = self._parse_title(tds[1])
            # 3. Время (сбор всех вариантов)
            time_text = self._parse_time(tds[2])
            # 4. Цена
            price_text = tds[3].css("::text").get(default="").strip()
            # 5. Билеты
            ticket_url, ticket_note = self._parse_tickets(tds[4])
            # 6. Описание из репертуара
            description = self._find_description(title, descriptions)

            yield AfishaAggregatorItem(
                venue=VENUE_PUPPET_HOUSE,
                title=title,
                date=f"{date_text} ({current_month})",
                time=time_text,
                price=price_text,
                age_rating=age_rating,
                description=description,
                ticket_url=ticket_url,
                ticket_note=ticket_note,
                url=url,
            )

    def _parse_title(self, td):
        """Извлекает название спектакля и возрастной рейтинг."""
        title_parts = td.css("::text").getall()
        clean_title_parts = []
        age_rating = None
        for part in title_parts:
            part = part.strip()
            if not part:
                continue
            if AGE_RATING_STRICT_RE.match(part):
                age_rating = part
                continue
            if part in PUPPET_HOUSE_TITLE_NOISE:
                continue
            clean_title_parts.append(part)
        return " ".join(clean_title_parts), age_rating

    def _parse_time(self, td):
        """Собирает все варианты времени начала."""
        time_parts = td.css("::text").getall()
        return ", ".join([t.strip() for t in time_parts if t.strip()])

    def _parse_tickets(self, td):
        """Возвращает ссылку на билеты и примечание к ней."""
        ticket_links = td.css("a::attr(href)").getall()
        if ticket_links:
            # Если ссылок несколько, склейка через " | "
            return " | ".join(ticket_links), TICKET_NOTE_BUY
        # Если ссылок нет, забрать текст (например, "Уточняйте по телефону")
        return None, td.css("::text").get(default="").strip()

    def _find_description(self, title, descriptions):
        """Ищет описание спектакля по названию в словаре репертуара."""
        clean_title = title.lower().strip()
        for key, desc in descriptions.items():
            clean_key = key.lower().strip()
            # Если название из репертуара есть в названии из расписания
            # (или наоборот)
            if clean_key in clean_title or clean_title in clean_key:
                return desc
        return None
