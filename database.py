# database.py
# Author: rayan benjelloun

import sqlite3
from contextlib import closing


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def get_department_sales(db_file, department_name, start_date, end_date):
    """Return recorded sales in cents for one department over a date range."""
    return query_one(
        db_file,
        """
        SELECT departments.name AS department, SUM(daily_sales.amount_cents) AS total_cents
        FROM daily_sales
        JOIN departments ON daily_sales.department_id = departments.department_id
        WHERE departments.name = ?
          AND daily_sales.sales_date BETWEEN ? AND ?
        GROUP BY departments.department_id, departments.name
        """,
        (department_name, start_date, end_date),
    )


def rank_departments(db_file, start_date, end_date):
    """Rank departments by recorded sales over an inclusive date range."""
    return query_all(
        db_file,
        """
        SELECT departments.name AS department,
               SUM(daily_sales.amount_cents) AS total_cents
        FROM daily_sales
        JOIN departments ON daily_sales.department_id = departments.department_id
        WHERE daily_sales.sales_date BETWEEN ? AND ?
        GROUP BY departments.department_id, departments.name
        ORDER BY total_cents DESC, department ASC
        """,
        (start_date, end_date),
    )


def find_department(db_file, department_id):
    """Return the department with this ID, or None."""
    return query_one(
        db_file,
        "SELECT * FROM departments WHERE department_id = ?",
        (department_id,),
    )


def find_sale(db_file, sale_id):
    """Return the daily sales record with this ID, or None."""
    return query_one(
        db_file,
        "SELECT * FROM daily_sales WHERE sale_id = ?",
        (sale_id,),
    )


def add_change_request(db_file, sale_id, proposed_amount_cents):
    """File a pending correction and return its request ID."""
    if find_sale(db_file, sale_id) is None:
        return None

    return change(
        db_file,
        """
        INSERT INTO change_requests (sale_id, proposed_amount_cents, status)
        VALUES (?, ?, ?)
        """,
        (sale_id, proposed_amount_cents, "pending"),
    )


def find_request(db_file, request_id):
    """Return the correction request with this ID, or None."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE request_id = ?",
        (request_id,),
    )


def waiting_requests(db_file):
    """Return pending requests in the order they were filed."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ? ORDER BY request_id",
        ("pending",),
    )


def approve_request(db_file, request_id):
    """Apply a pending correction once and mark it approved."""
    with closing(sqlite3.connect(db_file)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        request = conn.execute(
            """
            SELECT sale_id, proposed_amount_cents, status
            FROM change_requests
            WHERE request_id = ?
            """,
            (request_id,),
        ).fetchone()

        if request is None:
            return f"Request {request_id} was not found."

        sale_id, proposed_amount_cents, status = request
        if status != "pending":
            return f"Request {request_id} is already {status}."

        conn.execute(
            "UPDATE daily_sales SET amount_cents = ? WHERE sale_id = ?",
            (proposed_amount_cents, sale_id),
        )
        conn.execute(
            "UPDATE change_requests SET status = ? WHERE request_id = ?",
            ("approved", request_id),
        )

    return f"Request {request_id} approved."


def reject_request(db_file, request_id):
    """Reject a pending correction without changing the sale."""
    with closing(sqlite3.connect(db_file)) as conn, conn:
        updated = conn.execute(
            """
            UPDATE change_requests SET status = ?
            WHERE request_id = ? AND status = ?
            """,
            ("rejected", request_id, "pending"),
        )
        if updated.rowcount == 1:
            return f"Request {request_id} rejected."

        request = conn.execute(
            "SELECT status FROM change_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()

        if request is None:
            return f"Request {request_id} was not found."

        return f"Request {request_id} is already {request[0]}."


def all_sales(db_file):
    """Return all daily sales records with their department names."""
    return query_all(
        db_file,
        """
        SELECT daily_sales.sale_id,
               departments.name AS department,
               daily_sales.sales_date,
               daily_sales.amount_cents
        FROM daily_sales
        JOIN departments ON daily_sales.department_id = departments.department_id
        ORDER BY daily_sales.sale_id
        """,
    )


def sales_by_department(db_file):
    """Return the record count and total sales for each department."""
    return query_all(
        db_file,
        """
        SELECT departments.name AS department,
               COUNT(*) AS sales_records,
               SUM(daily_sales.amount_cents) AS total_cents
        FROM daily_sales
        JOIN departments ON daily_sales.department_id = departments.department_id
        GROUP BY departments.department_id, departments.name
        ORDER BY departments.name
        """,
    )


def set_sale_amount(db_file, sale_id, amount_cents):
    """Update the recorded sales amount for one sales record."""
    change(
        db_file,
        "UPDATE daily_sales SET amount_cents = ? WHERE sale_id = ?",
        (amount_cents, sale_id),
    )


def list_sales(db_file):
    """Return individual sales records with their department names."""
    return query_all(
        db_file,
        """
        SELECT daily_sales.sale_id,
               departments.name AS department,
               daily_sales.sales_date,
               daily_sales.amount_cents
        FROM daily_sales
        JOIN departments ON daily_sales.department_id = departments.department_id
        ORDER BY daily_sales.sales_date, departments.name
        """,
    )
