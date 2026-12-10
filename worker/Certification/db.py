"""SQLite storage for the Bristol Regional Food Network workers.

One database file is shared by all workers. Where it lives is set by the environment
variable FOOD_NETWORK_DB (default: food_network.db next to this file). Do not commit the
.db file (it is in .gitignore); commit schema.sql instead.

Tables: products, stock, certification_checks (see schema.sql).

Parameters are always passed to SQLite as placeholders (?), never built into the SQL string,
so product names and certificate numbers cannot change the query (SQL injection).

Written with generative AI assistance (see README, 'AI use declaration').
"""
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_FILE = Path(__file__).with_name("schema.sql")
DEFAULT_DB = Path(__file__).with_name("food_network.db")

STATUSES = {"PENDING", "AVAILABLE", "OUT_OF_STOCK", "OUT_OF_SEASON", "REJECTED"}


def db_path() -> str:
    return os.getenv("FOOD_NETWORK_DB", str(DEFAULT_DB))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _mask(certificate_number: str) -> str:
    """Keep the first four and last characters only, so full certificate numbers are not stored."""
    if not certificate_number:
        return "<empty>"
    return certificate_number[:4] + "***" + certificate_number[-1:]


@contextmanager
def connect():
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create the tables if they do not exist yet."""
    with connect() as conn:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))


def _ensure_product(conn, product_name: str) -> int:
    name = (product_name or "").strip() or "(unnamed product)"
    conn.execute(
        "INSERT OR IGNORE INTO products (product_name, updated_at) VALUES (?, ?)",
        (name, _now()),
    )
    return conn.execute("SELECT id FROM products WHERE product_name = ?", (name,)).fetchone()["id"]


def upsert_product(product_name, price=None, allergens=None, organic_claimed=None) -> int:
    """Create or update a product. Fields left as None keep their current value. Returns the product id."""
    with connect() as conn:
        pid = _ensure_product(conn, product_name)
        conn.execute(
            """UPDATE products
               SET price = COALESCE(?, price),
                   allergens = COALESCE(?, allergens),
                   organic_claimed = COALESCE(?, organic_claimed),
                   updated_at = ?
               WHERE id = ?""",
            (price, allergens, None if organic_claimed is None else int(bool(organic_claimed)), _now(), pid),
        )
        return pid


def set_stock(product_name, quantity, available_from=None, available_to=None) -> None:
    """Set the stock quantity and, optionally, the availability period (ISO dates, e.g. 2026-06-01)."""
    with connect() as conn:
        pid = _ensure_product(conn, product_name)
        conn.execute(
            """INSERT INTO stock (product_id, quantity, available_from, available_to, updated_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(product_id) DO UPDATE SET
                   quantity = excluded.quantity,
                   available_from = COALESCE(excluded.available_from, stock.available_from),
                   available_to = COALESCE(excluded.available_to, stock.available_to),
                   updated_at = excluded.updated_at""",
            (pid, int(quantity), available_from, available_to, _now()),
        )


def set_status(product_name, status) -> None:
    """Set the product status: PENDING, AVAILABLE, OUT_OF_STOCK, OUT_OF_SEASON or REJECTED."""
    if status not in STATUSES:
        raise ValueError(f"Unknown status {status!r}. Use one of {sorted(STATUSES)}")
    with connect() as conn:
        pid = _ensure_product(conn, product_name)
        conn.execute("UPDATE products SET status = ?, updated_at = ? WHERE id = ?", (status, _now(), pid))


def record_certification(product_name, certificate_number, status, reason="") -> int:
    """Store the result of a certification check and update products.organic_verified.

    VERIFIED sets organic_verified to 1, NOT_VERIFIED sets it to 0, and SERVICE_UNAVAILABLE
    leaves it unchanged (an outage says nothing about the certificate). Returns the check id.
    """
    with connect() as conn:
        pid = _ensure_product(conn, product_name)
        cur = conn.execute(
            """INSERT INTO certification_checks (product_id, certificate_masked, status, reason, checked_at)
               VALUES (?, ?, ?, ?, ?)""",
            (pid, _mask(certificate_number), status, reason, _now()),
        )
        if status in ("VERIFIED", "NOT_VERIFIED"):
            conn.execute(
                "UPDATE products SET organic_verified = ?, updated_at = ? WHERE id = ?",
                (1 if status == "VERIFIED" else 0, _now(), pid),
            )
        return cur.lastrowid


def get_product(product_name):
    """Return the product row (with stock) as a dict, or None."""
    name = (product_name or "").strip()
    with connect() as conn:
        row = conn.execute(
            """SELECT p.*, s.quantity, s.available_from, s.available_to
               FROM products p LEFT JOIN stock s ON s.product_id = p.id
               WHERE p.product_name = ?""",
            (name,),
        ).fetchone()
        return dict(row) if row else None


def certification_history(product_name):
    """Return all certification checks for a product, oldest first."""
    name = (product_name or "").strip()
    with connect() as conn:
        rows = conn.execute(
            """SELECT c.* FROM certification_checks c
               JOIN products p ON p.id = c.product_id
               WHERE p.product_name = ? ORDER BY c.id""",
            (name,),
        ).fetchall()
        return [dict(r) for r in rows]


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {db_path()}")