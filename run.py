from base import app, init, serve
from pydantic import BaseModel, Field
import booking
from typing import Literal
from fastapi import HTTPException
from base import tx
from domain import RuleViolation
from adapters import SQLiteOffice
from use_case import buy, UnknownShow, Occupied


class Choice(BaseModel, extra="forbid"):
    fare: Literal["regular", "student"] = "regular"
    show_id: int = Field(strict=True, gt=0)
    seat: int = Field(strict=True, ge=1, le=48)


@app.get("/api/tickets")
def tickets():
    return booking.snapshot()


@app.post("/api/tickets", status_code=201)
def purchase(body: Choice):
    try:
        return booking.issue(body.show_id, body.seat, body.fare)
    except RuleViolation as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/hex/tickets", status_code=201)
def purchase_hex(body: Choice):
    try:
        with tx(True) as db:
            return buy(SQLiteOffice(db), body.show_id, body.seat, body.fare)
    except RuleViolation as exc:
        raise HTTPException(422, str(exc)) from exc
    except UnknownShow as exc:
        raise HTTPException(404, "Такого концерта нет") from exc
    except Occupied as exc:
        raise HTTPException(409, "Место уже заняли. Выберите другое.") from exc


@app.delete("/api/tickets/{ticket_id}")
def revoke(ticket_id: int):
    return booking.cancel(ticket_id)


if __name__ == "__main__":
    init()
    serve()
