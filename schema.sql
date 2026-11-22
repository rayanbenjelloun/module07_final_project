PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS departments (
    department_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS daily_sales (
    sale_id INTEGER PRIMARY KEY,
    department_id INTEGER NOT NULL REFERENCES departments(department_id),
    sales_date TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    UNIQUE (department_id, sales_date)
);

CREATE TABLE IF NOT EXISTS change_requests (
    request_id INTEGER PRIMARY KEY,
    sale_id INTEGER NOT NULL REFERENCES daily_sales(sale_id),
    proposed_amount_cents INTEGER NOT NULL CHECK (proposed_amount_cents >= 0),
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'approved', 'rejected'))
);

INSERT OR IGNORE INTO departments (department_id, name) VALUES
    (1, 'Produce'),
    (2, 'Meat (Carnicería)'),
    (3, 'Pantry'),
    (4, 'Dairy'),
    (5, 'Bakery');

INSERT OR IGNORE INTO daily_sales
    (sale_id, department_id, sales_date, amount_cents)
VALUES
    (101, 1, '2026-11-20', 41000),
    (102, 2, '2026-11-20', 58000),
    (103, 3, '2026-11-20', 32500),
    (104, 4, '2026-11-20', 24000),
    (105, 5, '2026-11-20', 19500),
    (106, 1, '2026-11-19', 37000),
    (107, 2, '2026-11-19', 52000);