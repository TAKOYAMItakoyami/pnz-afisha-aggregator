from pathlib import Path

BOT_NAME = "afisha_aggregator"

SPIDER_MODULE = "afisha_aggregator.spiders"

NEWSPIDER_MODULE = SPIDER_MODULE
SPIDER_MODULES = [SPIDER_MODULE]

# Подчиняться правилам в robots.txt
ROBOTSTXT_OBEY = True

# Настройки параллелизма и троттлинга
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 5
AUTOTHROTTLE_MAX_DELAY = 60

RETRY_ENABLED = True
RETRY_TIMES = 2

# Настройки кэша
HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 3600  # Обновление кэша через ... секунд
HTTPCACHE_DIR = "httpcache"

# Настройки результата парсинга
BASE_DIR = Path(__file__).parent.parent
RESULTS_DIR = "results"

FEEDS = {
    f"{RESULTS_DIR}/afisha_%(time)s.csv": {
        "format": "csv",
        "fields": [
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
        ],
        "overwrite": True,
        "encoding": "utf-8",
    },
}

ITEM_PIPELINES = {
    "afisha_aggregator.pipelines.AfishaAggregatorPipeline": 300,
}

# Для параметров, значение которых по умолчанию является устаревшим
DOWNLOADER_MIDDLEWARE_RESPONSE_EXCEPTIONS = True
FEED_EXPORT_ENCODING = "utf-8"
FEED_MODE = "create"
