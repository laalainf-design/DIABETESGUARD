"""SQLite storage: child profiles, blood sugar history, meal and activity records."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

DB = str(Path(__file__).with_name("diabetesguard.db"))


@contextmanager
def connect(path=None):
    con = sqlite3.connect(path or DB)
    con.row_factory = sqlite3.Row
    con.executescript("""
        CREATE TABLE IF NOT EXISTS children(id INTEGER PRIMARY KEY, name TEXT, age INTEGER,
            target_low INTEGER, target_high INTEGER);
        CREATE TABLE IF NOT EXISTS readings(id INTEGER PRIMARY KEY, child_id INTEGER,
            glucose REAL, at TEXT);
        CREATE TABLE IF NOT EXISTS logs(id INTEGER PRIMARY KEY, child_id INTEGER,
            kind TEXT, details TEXT, at TEXT);
        CREATE TABLE IF NOT EXISTS reminders(id INTEGER PRIMARY KEY, child_id INTEGER,
            medicine TEXT, instructions TEXT, at TEXT);
    """)
    try:
        with con:
            yield con
    finally:
        con.close()


def now():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def add_child(name, age, low, high, path=None):
    with connect(path) as c:
        return c.execute("INSERT INTO children(name, age, target_low, target_high) VALUES(?,?,?,?)",
                         (name, age, low, high)).lastrowid


def update_child(cid, name, age, low, high, path=None):
    with connect(path) as c:
        c.execute("UPDATE children SET name=?, age=?, target_low=?, target_high=? WHERE id=?",
                  (name, age, low, high, cid))


def children(path=None):
    with connect(path) as c:
        return [dict(r) for r in c.execute("SELECT * FROM children ORDER BY id")]


def add_reading(cid, glucose, path=None, at=None):
    with connect(path) as c:
        c.execute("INSERT INTO readings(child_id, glucose, at) VALUES(?,?,?)", (cid, glucose, at or now()))


def readings(cid, path=None):
    with connect(path) as c:
        return [dict(r) for r in c.execute(
            "SELECT at, glucose FROM readings WHERE child_id=? ORDER BY at, id", (cid,))]


def add_log(cid, kind, details, path=None):
    with connect(path) as c:
        c.execute("INSERT INTO logs(child_id, kind, details, at) VALUES(?,?,?,?)", (cid, kind, details, now()))


def logs(cid, path=None):
    with connect(path) as c:
        return [dict(r) for r in c.execute(
            "SELECT at, kind, details FROM logs WHERE child_id=? ORDER BY id DESC", (cid,))]


def recent_context(cid, path=None, hours=3):
    since = (datetime.now() - timedelta(hours=hours)).isoformat(sep=" ", timespec="seconds")
    with connect(path) as c:
        rows = c.execute("SELECT DISTINCT kind FROM logs WHERE child_id=? AND at>=?", (cid, since))
        return {"recent_" + r["kind"] for r in rows}


def add_reminder(cid, medicine, instructions, at, path=None):
    with connect(path) as c:
        c.execute("INSERT INTO reminders(child_id, medicine, instructions, at) VALUES(?,?,?,?)",
                  (cid, medicine, instructions, at))


def reminders(cid, path=None):
    with connect(path) as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM reminders WHERE child_id=? ORDER BY at", (cid,))]


def delete_reminder(rid, path=None):
    with connect(path) as c:
        c.execute("DELETE FROM reminders WHERE id=?", (rid,))
