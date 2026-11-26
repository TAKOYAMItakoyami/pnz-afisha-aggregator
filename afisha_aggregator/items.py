from dataclasses import dataclass


@dataclass
class AfishaAggregatorItem:
    venue: str | None = None
    title: str | None = None
    date: str | None = None
    time: str | None = None
    price: str | None = None
    age_rating: str | None = None
    description: str | None = None
    ticket_url: str | None = None
    ticket_note: str | None = None
    url: str | None = None
