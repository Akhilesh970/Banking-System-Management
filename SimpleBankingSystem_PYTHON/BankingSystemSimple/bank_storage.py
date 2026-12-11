"""Local storage for the educational banking demo."""

import re
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "bank-demo.sqlite3"


@contextmanager
def database():
    with closing(sqlite3.connect(DATABASE, isolation_level="IMMEDIATE")) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                    pin TEXT NOT NULL, balance INTEGER NOT NULL CHECK (balance >= 0)
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY, account INTEGER NOT NULL, entry TEXT NOT NULL
                )
            """)
            initialized = connection.execute(
                "SELECT 1 FROM accounts LIMIT 1"
            ).fetchone()
            if not initialized:
                import_demo_accounts(connection)
            yield connection


def import_demo_accounts(connection):
    for path in sorted(ROOT.glob("*.txt")):
        if not path.stem.isascii() or not path.stem.isdecimal():
            continue
        pin, balance, number, name = path.read_text(encoding="utf-8").splitlines()[:4]
        account = int(number)
        connection.execute("INSERT INTO accounts VALUES (?, ?, ?, ?)", (account, name, pin, int(balance)))
        history_path = ROOT / f"{number}-rec.txt"
        if history_path.exists():
            entries = history_path.read_text(encoding="utf-8").splitlines()
            connection.executemany("INSERT INTO history (account, entry) VALUES (?, ?)",
                                   [(account, entry) for entry in entries])


def amount_from_text(text, *, allow_zero=False):
    if not re.fullmatch(r"[0-9]{1,12}", text.strip()):
        raise ValueError("Enter a whole number up to 12 digits.")
    amount = int(text)
    if not amount and not allow_zero:
        raise ValueError("Enter an amount greater than zero.")
    return amount


def create_account(name, pin, opening):
    with database() as connection:
        counter = int((ROOT / "Accnt_Record.txt").read_text().strip())
        number = connection.execute("SELECT MAX(id) FROM accounts").fetchone()[0]
        account = max(number or 0, counter) + 1
        connection.execute("INSERT INTO accounts VALUES (?, ?, ?, ?)", (account, name, pin, opening))
        log(connection, account, opening, opening)
        return account


def authenticate(account, name, pin):
    with database() as connection:
        return connection.execute(
            "SELECT 1 FROM accounts WHERE id = ? AND name = ? AND pin = ?",
            (account, name, pin),
        ).fetchone() is not None


def balance_for(account):
    with database() as connection:
        return connection.execute("SELECT balance FROM accounts WHERE id = ?", (account,)).fetchone()[0]


def history_for(account):
    with database() as connection:
        return [entry for (entry,) in connection.execute(
            "SELECT entry FROM history WHERE account = ? ORDER BY id", (account,)
        )]


def log(connection, account, change, balance):
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    entry = f"{date}   Change: {change:+d}   Balance: {balance}"
    connection.execute("INSERT INTO history (account, entry) VALUES (?, ?)", (account, entry))


def apply_transaction(account, change):
    with database() as connection:
        (previous,) = connection.execute("SELECT balance FROM accounts WHERE id = ?", (account,)).fetchone()
        balance = previous + change
        if balance < 0:
            raise ValueError("Insufficient funds.")
        connection.execute("UPDATE accounts SET balance = ? WHERE id = ?", (balance, account))
        log(connection, account, change, balance)
