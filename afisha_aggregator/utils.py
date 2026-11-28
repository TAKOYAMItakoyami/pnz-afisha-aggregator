from afisha_aggregator.constants import (
    AGE_RATING_SEARCH_RE,
    DATE_TIME_SEPARATOR,
)


def split_date_time(date_time_text):
    """
    Делит строку вида "12 ноября в 19:00" на дату и время.
    Возвращает пару (date_text, time_text), время пустое,
    если разделитель не найден.
    """
    if DATE_TIME_SEPARATOR not in date_time_text:
        return date_time_text, ""
    parts = date_time_text.split(DATE_TIME_SEPARATOR)
    return parts[0].strip(), parts[1].strip()


def extract_age_rating(text):
    """
    Вырезает возрастной рейтинг из текста.
    Возвращает пару (age_rating, cleaned_text).
    """
    match = AGE_RATING_SEARCH_RE.search(text)
    if not match:
        return None, text
    age_rating = match.group(1)
    return age_rating, text.replace(age_rating, "").strip()


def join_text_parts(parts, separator=" "):
    """Склеивает непустые текстовые узлы через разделитель."""
    return separator.join([part.strip() for part in parts if part.strip()])
