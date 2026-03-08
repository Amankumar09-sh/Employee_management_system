"""
Employee Management System - Database Module
Handles SQLite operations for employee data.
"""

import sqlite3


def get_connection():
    """Return a connection to the employees database."""
    conn = sqlite3.connect("employees.db")
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


def init_db():
    """Create the employees table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id TEXT PRIMARY KEY,
            emp_name TEXT NOT NULL,
            department TEXT,
            email TEXT,
            phone TEXT,
            position TEXT,
            salary REAL,
            join_date TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_employee(emp_id, emp_name, department="", email="", phone="", position="", salary="", join_date=""):
    """Insert a new employee."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO employees (emp_id, emp_name, department, email, phone, position, salary, join_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (emp_id, emp_name, department, email, phone, position, salary or None, join_date or None))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Duplicate emp_id
    finally:
        conn.close()


def get_all_employees():
    """Return all employees as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees ORDER BY emp_id")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_employee_by_id(emp_id):
    """Return one employee by emp_id or None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE emp_id = ?", (emp_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_employee(emp_id, emp_name, department="", email="", phone="", position="", salary="", join_date=""):
    """Update an existing employee by emp_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE employees SET
            emp_name=?, department=?, email=?, phone=?, position=?, salary=?, join_date=?
        WHERE emp_id=?
    """, (emp_name, department, email, phone, position, salary or None, join_date or None, emp_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated


def delete_employee(emp_id):
    """Delete an employee by emp_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE emp_id = ?", (emp_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def search_employees(query):
    """Search employees by name, id, department, or email."""
    conn = get_connection()
    cursor = conn.cursor()
    pattern = f"%{query}%"
    cursor.execute("""
        SELECT * FROM employees WHERE
        emp_id LIKE ? OR emp_name LIKE ? OR department LIKE ? OR email LIKE ?
        ORDER BY emp_id
    """, (pattern, pattern, pattern, pattern))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
