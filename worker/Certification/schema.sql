-- SQLite schema shared by the Bristol Regional Food Network workers.
-- Safe to run more than once (CREATE TABLE IF NOT EXISTS).

CREATE TABLE IF NOT EXISTS products (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name     TEXT    NOT NULL UNIQUE,
    price            REAL    CHECK (price IS NULL OR price > 0),
    allergens        TEXT,
    organic_claimed  INTEGER NOT NULL DEFAULT 0 CHECK (organic_claimed IN (0, 1)),
    organic_verified INTEGER NOT NULL DEFAULT 0 CHECK (organic_verified IN (0, 1)),
    status           TEXT    NOT NULL DEFAULT 'PENDING'
                     CHECK (status IN ('PENDING', 'AVAILABLE', 'OUT_OF_STOCK', 'OUT_OF_SEASON', 'REJECTED')),
    updated_at       TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS stock (
    product_id     INTEGER PRIMARY KEY REFERENCES products (id) ON DELETE CASCADE,
    quantity       INTEGER NOT NULL CHECK (quantity >= 0),
    available_from TEXT,
    available_to   TEXT,
    updated_at     TEXT    NOT NULL
);

-- Audit trail of every certification check. Only a masked certificate number is stored.
CREATE TABLE IF NOT EXISTS certification_checks (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id         INTEGER NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    certificate_masked TEXT    NOT NULL,
    status             TEXT    NOT NULL CHECK (status IN ('VERIFIED', 'NOT_VERIFIED', 'SERVICE_UNAVAILABLE')),
    reason             TEXT,
    checked_at         TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_checks_product ON certification_checks (product_id);