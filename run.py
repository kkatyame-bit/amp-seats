from base import app, init, serve
from pydantic import BaseModel, Field
import booking


class Choice(BaseModel, extra="forbid"):
    show_id: int = Field(strict=True, gt=0)
    seat: int = Field(strict=True, ge=1, le=48)


@app.get("/api/tickets")
def tickets():
    return booking.snapshot()


@app.post("/api/tickets", status_code=201)
def purchase(body: Choice):
    return booking.issue(body.show_id, body.seat)


@app.delete("/api/tickets/{ticket_id}")
def revoke(ticket_id: int):
    return booking.cancel(ticket_id)


if __name__ == "__main__":
    init()
    serve()
