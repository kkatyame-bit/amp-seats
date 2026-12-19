"""Интеграционная проверка на отдельных портах и временной SQLite."""
import os
import subprocess
import sys
import socket
import time
import tempfile
from pathlib import Path
import httpx
import sqlite3


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def verify(c, db):
    assert c.get("/").status_code == 200
    assert "data-live" in c.get("/").text
    assert c.get("/api/docs").status_code == 200
    choice = {"show_id": 1, "seat": 3}
    r = c.post("/api/tickets", json=choice)
    assert r.status_code == 201 and r.json()["amount"] == 2400
    assert c.post("/api/tickets", json=choice).status_code == 409
    assert c.post("/api/tickets", json=choice | {"seat": 49}).status_code == 422
    assert len(c.get("/api/tickets").json()) == 1
    assert c.delete("/api/tickets/1").status_code == 200
    assert c.post("/api/tickets", json=choice).status_code == 201
    for endpoint in ("/api/tickets", "/api/hex/tickets"):
        assert c.post(endpoint, json=choice | {"seat": 0}).status_code == 422
        invalid = c.post(endpoint, json=choice | {"seat": 16, "fare": "student"})
        assert invalid.status_code == 422 and "третьего" in invalid.json()["detail"]
        assert c.post(endpoint, json=choice).status_code == 409
        r = c.post(endpoint, json=choice | {"seat": 17, "fare": "student"})
        assert r.status_code == 201 and r.json()["amount"] == 1520
        assert c.delete("/api/tickets/" + str(r.json()["id"])).status_code == 200
    history = c.get("/api/insights").json()
    assert history and "value" in history[0]
    assert len(c.get("/api/lab").json()) == 10
    assert c.get("/api/insights").json() == history
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


def verify_boundaries(client):
    """Три отрицательных примера после основного сценария на временной базе."""
    import json
    here = Path(__file__).parent
    probes = json.loads((here / "guide.json").read_text(encoding="utf-8"))["study"]["probes"]
    before = client.get("/api/insights").json()
    snapshots = []
    for case in probes:
        reply = client.post(case["route"], json=case["request"])
        assert reply.status_code == case["status"], (case, reply.text)
        assert case["expected"] in reply.text, reply.text
        assert reply.headers["X-Request-ID"]
        assert reply.headers["Cache-Control"] == "no-store"
        assert client.get("/api/insights").json() == before
        snapshots.append({"body": reply.json(), "contentType": reply.headers["content-type"]})
    path = here / "examples.json"
    if "--record-examples" in sys.argv:
        path.write_bytes((json.dumps(snapshots, ensure_ascii=False, indent=2) + "\n").encode())
    else:
        saved = json.loads(path.read_text(encoding="utf-8"))
        assert saved == snapshots, "Проверьте изменения контракта перед обновлением примеров"


def check():
    with tempfile.TemporaryDirectory() as work:
        addr = port()
        database = Path(work) / "test.db"
        env = dict(os.environ, PORT=str(addr), RPC_PORT=str(port()),
                   APP_DB=str(database), BIND="127.0.0.1")
        proc = subprocess.Popen([sys.executable, "-B", "run.py"], env=env)
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{addr}", trust_env=False) as c:
                for _ in range(120):
                    assert proc.poll() is None, "Ошибка при запуске"
                    try:
                        if c.get("/api/health").status_code == 200:
                            break
                    except httpx.RequestError:
                        pass
                    time.sleep(.15)
                else:
                    raise RuntimeError("Не дождались сервера")
                db = sqlite3.connect(database)
                try:
                    verify(c, db)
                    verify_boundaries(c)
                finally:
                    db.close()
        finally:
            proc.terminate()
            proc.wait(timeout=10)
        print("OK amp-seats")


if __name__ == "__main__":
    from use_case import buy

    class TestOffice:
        def base_price(self, show_id):
            return 1900

        def reserve(self, show_id, seat, amount, fare):
            assert (show_id, seat, amount, fare) == (1, 17, 1520, "student")
            return 77

    assert buy(TestOffice(), 1, 17, "student")["id"] == 77
    check()
