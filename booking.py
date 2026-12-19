"""Service Layer. Одна транзакция на каждый бизнес-сценарий."""
import sqlite3
from fastapi import HTTPException
from base import tx
import repository


def snapshot():
    with tx() as db:
        return repository.active(db)


def issue(show_id, seat):
    with tx(True) as db:
        show = repository.show(db, show_id)
        if not show:
            raise HTTPException(404, "Такого концерта нет")
        amount = show["price"] + (500 if seat <= 16 else 0)
        try:
            number = repository.insert(db, show_id, seat, amount)
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorname != "SQLITE_CONSTRAINT_UNIQUE":
                raise
            raise HTTPException(409, "Место уже заняли. Выберите другое.") from exc
        return {"id": number, "show_id": show_id, "seat": seat, "amount": amount}


def cancel(ticket_id):
    with tx(True) as db:
        if not repository.deactivate(db, ticket_id):
            raise HTTPException(404, "Билет уже отменён")
        return {"cancelled": ticket_id}
