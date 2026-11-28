import csv
import os
from pathlib import Path

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

# Классы пауков
from afisha_aggregator.spiders.puppet_house import PuppetHouseSpider
from afisha_aggregator.spiders.the_house_of_meyerhold import (
    TheHouseOfMeyerholdSpider
)
from afisha_aggregator.spiders.penzakoncert import PenzakoncertSpider
from afisha_aggregator.spiders.ckid import CkidSpider
from afisha_aggregator.constants import (
    FIELD_NAMES,
    RESULTS_DIR_NAME,
    VENUE_CKID,
    VENUE_MEYERHOLD,
    VENUE_PENZAKONCERT,
    VENUE_PUPPET_HOUSE,
)


BASE_DIR = Path(__file__).parent
RESULTS_DIR = BASE_DIR / RESULTS_DIR_NAME
OUTPUT_FILE = RESULTS_DIR / "all_events.csv"

# Класс паука, имя файла, название площадки — для итоговой сводки
SPIDERS_INFO = [
    (PuppetHouseSpider, "puppet_house.csv", VENUE_PUPPET_HOUSE),
    (TheHouseOfMeyerholdSpider, "meyerhold.csv", VENUE_MEYERHOLD),
    (PenzakoncertSpider, "penzakoncert.csv", VENUE_PENZAKONCERT),
    (CkidSpider, "ckid.csv", VENUE_CKID),
]


def clean_results_dir():
    """Удаляет старые файлы из папки results, чтобы не было дублей."""
    if RESULTS_DIR.exists():
        for item in RESULTS_DIR.iterdir():
            if item.is_file() and item.suffix == ".csv":
                item.unlink()
    else:
        RESULTS_DIR.mkdir()
    print("Папка results очищена от старых файлов.")


def merge_csvs():
    """Объединяет все CSV-файлы из папки results в один общий файл."""
    csv_files = [
        f for f in RESULTS_DIR.glob("*.csv") if f.name != OUTPUT_FILE.name
    ]
    if not csv_files:
        print("Нет файлов для объединения.")
        return

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as outfile:
        writer = csv.writer(outfile)
        header_written = False
        for file_path in sorted(csv_files):
            with open(
                file_path, "r", newline="", encoding="utf-8-sig"
            ) as infile:
                reader = csv.reader(infile)
                try:
                    header = next(reader)
                except StopIteration:
                    continue
                if not header_written:
                    writer.writerow(header)
                    header_written = True
                for row in reader:
                    writer.writerow(row)
    print(f"\nАГРЕГАЦИЯ ЗАВЕРШЕНА! Все мероприятия сохранены в: {OUTPUT_FILE}")


def summarize():
    """Итоговая сводка: сколько мероприятий собрал каждый паук."""
    if not OUTPUT_FILE.exists():
        print(
            "Общий файл не создан. Запустите с подробным логом: "
            "SCRAPY_LOG_LEVEL=DEBUG python run_all.py"
        )
        return
    counts = {}
    with open(OUTPUT_FILE, newline="", encoding="utf-8-sig") as infile:
        for row in csv.DictReader(infile):
            venue = (row.get("venue") or "").strip()
            counts[venue] = counts.get(venue, 0) + 1
    print("\nИтог по площадкам:")
    for _, _, venue in SPIDERS_INFO:
        count = counts.get(venue, 0)
        warning = "" if count else "  <-- ПУСТО, проверь паука!"
        print(f"  {venue}: {count}{warning}")


def main():
    # Очистка папки
    clean_results_dir()
    # Настройка Scrapy
    settings = get_project_settings()
    # Отключение кэша, чтобы пауки каждый раз брали свежие данные
    settings.set("HTTPCACHE_ENABLED", False)
    settings.set("LOG_LEVEL", os.environ.get("SCRAPY_LOG_LEVEL", "ERROR"))
    process = CrawlerProcess(settings)
    print("Запуск всех пауков... Это может занять пару минут.\n")
    for spider_class, filename, _venue in SPIDERS_INFO:
        spider_class.custom_settings = {
            "FEEDS": {
                f"{RESULTS_DIR}/{filename}": {
                    "format": "csv",
                    "fields": FIELD_NAMES,
                    "overwrite": True,
                    # utf-8-sig (с BOM) — чтобы кириллица корректно
                    # открывалась в Excel
                    "encoding": "utf-8-sig",
                }
            }
        }
        print(f"Запуск паука: {spider_class.name} -> {filename}")
        process.crawl(spider_class)
    # Запуск процесса (блокирует выполнение, пока все пауки не закончат)
    process.start()
    print("\nВсе пауки отработали. Склейка результатов...")
    merge_csvs()
    summarize()


if __name__ == "__main__":
    main()
