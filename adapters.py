"""Исходящий адаптер перевёл строки и исключения SQLite на язык порта."""
import sqlite3
import repository
from use_case import Occupied


class SQLiteOffice:
    def __init__(self, connection):
        self.db = connection

    def base_price(self, show_id):
        row = repository.show(self.db, show_id)
        return row["price"] if row else None

    def reserve(self, show_id, seat, amount, fare):
        try:
            return repository.insert(self.db, show_id, seat, amount, fare)
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorname != "SQLITE_CONSTRAINT_UNIQUE":
                raise
            raise Occupied() from exc
