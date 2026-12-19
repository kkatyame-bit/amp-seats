CREATE TABLE IF NOT EXISTS shows(
  id INTEGER PRIMARY KEY, title TEXT NOT NULL, day TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>0)
);
INSERT OR IGNORE INTO shows VALUES
(1,'Северный свет','2027-06-18',1900),(2,'Тихий океан','2027-06-19',2300),(3,'Линии джаза','2027-06-20',1600);
CREATE TABLE IF NOT EXISTS tickets(
  id INTEGER PRIMARY KEY, show_id INTEGER NOT NULL REFERENCES shows(id),
  seat INTEGER NOT NULL CHECK(seat BETWEEN 1 AND 48),
  fare TEXT NOT NULL DEFAULT 'regular' CHECK(fare IN ('regular','student')),
  amount INTEGER NOT NULL CHECK(amount>0), cancelled INTEGER NOT NULL DEFAULT 0 CHECK(cancelled IN(0,1))
);
CREATE UNIQUE INDEX IF NOT EXISTS occupied ON tickets(show_id,seat) WHERE cancelled=0;

CREATE TABLE IF NOT EXISTS change_log(
    seq INTEGER PRIMARY KEY,
    action TEXT NOT NULL,
    entity TEXT NOT NULL,
    value INTEGER NOT NULL,
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TRIGGER IF NOT EXISTS audit_tickets
AFTER INSERT ON tickets
BEGIN
    INSERT INTO change_log(action,entity,value)
    VALUES('продажа',NEW.id,NEW.amount);
END;
CREATE TRIGGER IF NOT EXISTS audit_cancellation
AFTER UPDATE OF cancelled ON tickets
WHEN OLD.cancelled=0 AND NEW.cancelled=1
BEGIN
    INSERT INTO change_log(action,entity,value)
    VALUES('отмена',NEW.id,-OLD.amount);
END;
