import sqlite3
from contextlib import closing
from pathlib import Path


ORDER_ID = "ORD-1042"


def seed_database(path: Path) -> None:
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, status TEXT)")
        db.execute("INSERT INTO orders VALUES (?, ?)", (ORDER_ID, "Ready to ship"))


def fetch_order(path: Path, log):
    log(f"INFO orders.lookup id={ORDER_ID}")
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute("SELECT status FROM orders WHERE id=?", (ORDER_ID,)).fetchone()
    except sqlite3.Error as error:
        log(f"ERROR orders.database file={path.name} error={error}")
        log("ERROR orders.lookup result=unavailable")
        return None
    if row is None:
        log("WARN orders.lookup result=missing")
        return None
    log(f"INFO orders.lookup result=ok id={ORDER_ID}")
    return row[0]
