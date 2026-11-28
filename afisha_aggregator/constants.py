import re

# --- Площадки ---
VENUE_CKID = "Центр культуры и досуга"
VENUE_PENZAKONCERT = "Пензаконцерт"
VENUE_PUPPET_HOUSE = "Кукольный дом"
VENUE_MEYERHOLD = "Дом Мейерхольда"

# --- Домены и адреса страниц ---
CKID_DOMAIN = "xn----8sbkfkcn2aq9d.xn--p1ai"
CKID_BASE_URL = f"https://{CKID_DOMAIN}/"
CKID_AFISHA_URL = f"{CKID_BASE_URL}афиша/"

PENZAKONCERT_AFISHA_URL = "https://penzakoncert.ru/afisha"

PUPPET_HOUSE_DOMAIN = "puppet-house.ru"
PUPPET_HOUSE_REPERTUAR_URL = "https://puppet-house.ru/repertuar/"
PUPPET_HOUSE_SCHEDULE_URL = "https://puppet-house.ru/расписание-спектаклей/"

MEYERHOLD_DOMAIN = "dommeyerholda.ru"
MEYERHOLD_CURRENT_REPERTUAR_URL = (
    "https://dommeyerholda.ru/category/spektakli/tekushchij-repertuar/"
)
MEYERHOLD_ARCHIVE_REPERTUAR_URL = (
    "https://dommeyerholda.ru/category/spektakli/arkhivnye-spektakli/"
)
MEYERHOLD_SCHEDULE_URL = "https://dommeyerholda.ru/repertuar-na-oktyabr-2024/"
MEYERHOLD_CURRENT_REPERTUAR_MARKER = "tekushchij-repertuar"
MEYERHOLD_ARCHIVE_REPERTUAR_MARKER = "arkhivnye-spektakli"
MEYERHOLD_INTICKETS_URL = "http://iframeab-pre10933.intickets.ru/events/"

# --- Примечания к билетам ---
TICKET_NOTE_BUY = "Купить билет"
TICKET_NOTE_AT_BOX_OFFICE = "Уточняйте в кассе"
TICKET_NOTE_ON_SITE = "Уточняйте на сайте"
TICKET_NOTE_FREE_ENTRY = "Вход свободный"
FREE_ENTRY_PRICE = "0"

# --- Разбор текста ---
DATE_TIME_SEPARATOR = " в "
FREE_ENTRY_KEYWORD = "свободный"
BUY_BUTTON_TEXT = "Купить билет"
ONCLICK_TICKET_URL_RE = re.compile(r"window\.open\('([^']+)'\)")

# --- Разбор таблиц расписания ---
TABLE_HEADER_ROWS = 1
MIN_EVENT_COLUMNS = 5
PRICE_TICKETS_LABEL = "Билеты"
SCHEDULE_MAIN_HEADING = "Расписание спектаклей"
UNKNOWN_TITLE_FALLBACK = "Неизвестный спектакль"

# --- Шум, который не входит в название спектакля ---
PUPPET_HOUSE_TITLE_NOISE = ("ПРЕМЬЕРА!", "Большой зал", "Малый зал")
MEYERHOLD_TITLE_NOISE = ("ПРЕМЬЕРА", "Спектакль забронирован")

# --- Возрастной рейтинг ---
AGE_RATING_SEARCH_RE = re.compile(r"\b(\d{1,2}\+)")
AGE_RATING_STRICT_RE = re.compile(r"^\d+\+$")

# --- Экспорт результатов ---
RESULTS_DIR_NAME = "results"
# utf-8-sig (с BOM) — чтобы кириллица корректно открывалась в Excel
CSV_ENCODING = "utf-8-sig"
FIELD_NAMES = [
    "venue",
    "title",
    "date",
    "time",
    "price",
    "age_rating",
    "description",
    "ticket_url",
    "ticket_note",
    "url",
]
