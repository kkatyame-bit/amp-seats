"""Порт принадлежит сценарию. Реализацию передаёт вызывающая сторона."""
from typing import Protocol
from domain import Seat, ticket_price


class UnknownShow(Exception):
    pass


class Occupied(Exception):
    pass


class BoxOffice(Protocol):
    def base_price(self, show_id: int) -> int | None: ...
    def reserve(self, show_id: int, seat: int, amount: int, fare: str) -> int: ...


def buy(port: BoxOffice, show_id: int, seat: int, fare: str):
    base = port.base_price(show_id)
    if base is None:
        raise UnknownShow()
    amount = ticket_price(base, Seat(seat), fare)
    number = port.reserve(show_id, seat, amount, fare)
    return {"id": number, "show_id": show_id, "seat": seat, "amount": amount, "fare": fare}
