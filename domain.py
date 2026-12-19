"""Правила зала. Здесь нет ни FastAPI, ни SQL."""
from dataclasses import dataclass


class RuleViolation(ValueError):
    pass


@dataclass(frozen=True)
class Seat:
    number: int

    def __post_init__(self):
        if type(self.number) is not int or not 1 <= self.number <= 48:
            raise RuleViolation("Допустимы места с 1 по 48")

    @property
    def row(self):
        return 1 + (self.number - 1) // 8


def ticket_price(base, seat, fare):
    """Учебная льгота по тарифу student действует с третьего ряда."""
    if fare not in ("regular", "student"):
        raise RuleViolation("Неизвестный тариф")
    if fare == "student":
        if seat.row <= 2:
            raise RuleViolation("Студенческий тариф действует с третьего ряда")
        return base - base // 5
    return base + (500 if seat.row <= 2 else 0)
