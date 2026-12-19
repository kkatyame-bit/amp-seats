"""Repository Layer. Только SQL и преобразование строк, без HTTP и расчёта цены."""
from base import rows


def active(db):
    return rows(db, "SELECT t.*,s.day,s.title FROM tickets t JOIN shows s "
                "ON s.id=t.show_id WHERE cancelled=0 ORDER BY t.id DESC")


def show(db, show_id):
    return db.execute("SELECT price FROM shows WHERE id=?", (show_id,)).fetchone()


def insert(db, show_id, seat, amount, fare):
    cursor = db.execute("INSERT INTO tickets(show_id,seat,amount,fare) VALUES (?,?,?,?)",
                        (show_id, seat, amount, fare))
    return cursor.lastrowid


def deactivate(db, ticket_id):
    changed = db.execute("UPDATE tickets SET cancelled=1 WHERE id=? AND cancelled=0", (ticket_id,))
    return changed.rowcount
