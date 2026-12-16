

import sqlite3
import hashlib
import secrets
from pathlib import Path
from datetime import date, datetime

import pandas as pd


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_PATH = Path(__file__).parent / "data" / "pennywise.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ==========================================
# PASSWORD SECURITY
# ==========================================

def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return f"{salt}${password_hash}"


def verify_password(password, stored_password, salt=None):
    try:
        if salt:
            saved_hash = stored_password
        else:
            salt, saved_hash = stored_password.split("$")

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            600000
        ).hex()

        return secrets.compare_digest(password_hash, saved_hash)

    except (ValueError, AttributeError):
        return False


# ==========================================
# DATABASE INITIALIZATION AND MIGRATIONS
# ==========================================

def init_db():
    with get_connection() as conn:

        # Users
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                name TEXT,
                email TEXT,
                salt TEXT,
                password_hash TEXT
            )
        """)

        user_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        required_user_columns = {
            "username": "TEXT",
            "name": "TEXT",
            "email": "TEXT",
            "salt": "TEXT",
            "password_hash": "TEXT"
        }

        for column, data_type in required_user_columns.items():
            if column not in user_columns:
                conn.execute(
                    f"ALTER TABLE users ADD COLUMN {column} {data_type}"
                )

        users = conn.execute(
            "SELECT id, username, name FROM users ORDER BY id"
        ).fetchall()

        used_usernames = set()

        for user in users:
            existing = user["username"]

            if existing and existing.strip():
                candidate = existing.strip()
            elif user["name"] and user["name"].strip():
                candidate = user["name"].strip()
            else:
                candidate = f"user_{user['id']}"

            original = candidate
            counter = 1

            while candidate.casefold() in used_usernames:
                candidate = f"{original}_{user['id']}_{counter}"
                counter += 1

            used_usernames.add(candidate.casefold())

            conn.execute(
                "UPDATE users SET username = ? WHERE id = ?",
                (candidate, user["id"])
            )

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_username
            ON users(username)
        """)

        # Transactions
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL
                    CHECK(type IN ('Income', 'Expense')),
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                transaction_date TEXT NOT NULL,
                description TEXT DEFAULT '',
                user_id INTEGER
            )
        """)

        transaction_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(transactions)"
            ).fetchall()
        }

        if "user_id" not in transaction_columns:
            conn.execute(
                "ALTER TABLE transactions ADD COLUMN user_id INTEGER"
            )

        users = conn.execute(
            "SELECT id FROM users ORDER BY id"
        ).fetchall()

        # Assign legacy transactions only when there is exactly one user.
        if len(users) == 1:
            conn.execute("""
                UPDATE transactions
                SET user_id = ?
                WHERE user_id IS NULL
            """, (users[0]["id"],))

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_transactions_user_date
            ON transactions(user_id, transaction_date)
        """)

        # Monthly budgets
        conn.execute("""
            CREATE TABLE IF NOT EXISTS monthly_budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                month TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                UNIQUE(user_id, month)
            )
        """)

        # Savings goals
        conn.execute("""
            CREATE TABLE IF NOT EXISTS savings_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                goal_name TEXT NOT NULL,
                target_amount REAL NOT NULL CHECK(target_amount > 0),
                current_amount REAL NOT NULL DEFAULT 0
                    CHECK(current_amount >= 0),
                target_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Recurring transaction schedules
        conn.execute("""
            CREATE TABLE IF NOT EXISTS recurring_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                type TEXT NOT NULL
                    CHECK(type IN ('Income', 'Expense')),
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                frequency TEXT NOT NULL,
                next_date TEXT NOT NULL,
                description TEXT DEFAULT '',
                active INTEGER NOT NULL DEFAULT 1
                    CHECK(active IN (0, 1)),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_goals_user
            ON savings_goals(user_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_recurring_user
            ON recurring_transactions(user_id, active)
        """)


# ==========================================
# USER REGISTRATION
# ==========================================

def register_user(username, password):
    username = username.strip()

    if len(username) < 3:
        return False, "Username must have at least 3 characters."

    if len(password) < 6:
        return False, "Password must have at least 6 characters."

    salt, password_hash = hash_password(password).split("$")

    try:
        with get_connection() as conn:
            columns = {
                row["name"]
                for row in conn.execute(
                    "PRAGMA table_info(users)"
                ).fetchall()
            }

            values = {}

            if "username" in columns:
                values["username"] = username

            if "name" in columns:
                values["name"] = username

            if "email" in columns:
                values["email"] = f"{username}@pennywise.local"

            if "salt" in columns:
                values["salt"] = salt

            if "password_hash" in columns:
                values["password_hash"] = password_hash

            column_names = ", ".join(values.keys())
            placeholders = ", ".join("?" for _ in values)

            conn.execute(
                f"""
                INSERT INTO users ({column_names})
                VALUES ({placeholders})
                """,
                tuple(values.values())
            )

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Username already exists."


# ==========================================
# USER LOGIN
# ==========================================

def login_user(username, password):
    username = username.strip()

    with get_connection() as conn:
        user = conn.execute("""
            SELECT *
            FROM users
            WHERE username = ?
               OR name = ?
               OR email = ?
            LIMIT 1
        """, (username, username, username)).fetchone()

    if user is None:
        return None

    if verify_password(
        password,
        user["password_hash"],
        user["salt"]
    ):
        result = dict(user)
        result["username"] = result.get("username") or result.get("name")
        return result

    return None


# ==========================================
# TRANSACTIONS
# ==========================================

def add_transaction(
    transaction_type,
    category,
    amount,
    transaction_date,
    description="",
    user_id=None
):
    if transaction_type not in ("Income", "Expense"):
        raise ValueError("Invalid transaction type.")

    if not category or not category.strip():
        raise ValueError("Category cannot be empty.")

    amount = float(amount)

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if user_id is None:
        raise ValueError("User ID is required.")

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO transactions
            (type, category, amount, transaction_date, description, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            transaction_type,
            category.strip(),
            amount,
            str(transaction_date),
            description.strip(),
            user_id
        ))


def get_transactions(user_id=None):
    if user_id is None:
        raise ValueError("User ID is required.")

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM transactions
            WHERE user_id = ?
            ORDER BY transaction_date DESC, id DESC
        """, (user_id,)).fetchall()

    return pd.DataFrame(
        [dict(row) for row in rows],
        columns=[
            "id", "type", "category", "amount",
            "transaction_date", "description", "user_id"
        ]
    )


def delete_transaction(transaction_id, user_id=None):
    if user_id is None:
        raise ValueError("User ID is required.")

    with get_connection() as conn:
        conn.execute("""
            DELETE FROM transactions
            WHERE id = ? AND user_id = ?
        """, (transaction_id, user_id))


# ==========================================
# MONTHLY BUDGETS
# ==========================================

def set_monthly_budget(user_id, month, amount):
    if user_id is None:
        raise ValueError("User ID is required.")

    amount = float(amount)

    if amount <= 0:
        raise ValueError("Budget must be greater than zero.")

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO monthly_budgets (user_id, month, amount)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, month)
            DO UPDATE SET amount = excluded.amount
        """, (user_id, month, amount))


def get_monthly_budget(user_id, month):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT amount
            FROM monthly_budgets
            WHERE user_id = ? AND month = ?
        """, (user_id, month)).fetchone()

    return float(row["amount"]) if row else 0.0


# ==========================================
# SAVINGS GOALS
# ==========================================

def add_savings_goal(
    user_id,
    goal_name,
    target_amount,
    current_amount=0,
    target_date=None
):
    if user_id is None:
        raise ValueError("User ID is required.")

    goal_name = goal_name.strip()
    target_amount = float(target_amount)
    current_amount = float(current_amount)

    if not goal_name:
        raise ValueError("Goal name cannot be empty.")

    if target_amount <= 0:
        raise ValueError("Target amount must be greater than zero.")

    if current_amount < 0 or current_amount > target_amount:
        raise ValueError("Current savings must be between zero and the target.")

    if target_date:
        date.fromisoformat(str(target_date))

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO savings_goals
            (user_id, goal_name, target_amount, current_amount, target_date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            goal_name,
            target_amount,
            current_amount,
            str(target_date) if target_date else None
        ))


def get_savings_goals(user_id):
    if user_id is None:
        raise ValueError("User ID is required.")

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM savings_goals
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

    return pd.DataFrame([dict(row) for row in rows])


def update_savings_goal(goal_id, user_id, current_amount):
    current_amount = float(current_amount)

    if current_amount < 0:
        raise ValueError("Savings cannot be negative.")

    with get_connection() as conn:
        goal = conn.execute("""
            SELECT target_amount
            FROM savings_goals
            WHERE id = ? AND user_id = ?
        """, (goal_id, user_id)).fetchone()

        if goal is None:
            raise ValueError("Savings goal not found.")

        if current_amount > float(goal["target_amount"]):
            raise ValueError("Savings cannot exceed the goal target.")

        conn.execute("""
            UPDATE savings_goals
            SET current_amount = ?
            WHERE id = ? AND user_id = ?
        """, (current_amount, goal_id, user_id))


def delete_savings_goal(goal_id, user_id):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM savings_goals
            WHERE id = ? AND user_id = ?
        """, (goal_id, user_id))


# ==========================================
# RECURRING TRANSACTIONS
# ==========================================

def add_recurring_transaction(
    user_id,
    transaction_type,
    category,
    amount,
    frequency,
    next_date,
    description=""
):
    if user_id is None:
        raise ValueError("User ID is required.")

    if transaction_type not in ("Income", "Expense"):
        raise ValueError("Invalid transaction type.")

    if not category or not category.strip():
        raise ValueError("Category cannot be empty.")

    amount = float(amount)

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if frequency not in ("Daily", "Weekly", "Monthly", "Yearly"):
        raise ValueError("Invalid recurring frequency.")

    date.fromisoformat(str(next_date))

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO recurring_transactions
            (
                user_id, type, category, amount,
                frequency, next_date, description
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            transaction_type,
            category.strip(),
            amount,
            frequency,
            str(next_date),
            description.strip()
        ))


def get_recurring_transactions(user_id):
    if user_id is None:
        raise ValueError("User ID is required.")

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM recurring_transactions
            WHERE user_id = ?
            ORDER BY next_date ASC
        """, (user_id,)).fetchall()

    return pd.DataFrame([dict(row) for row in rows])


def set_recurring_transaction_status(schedule_id, user_id, active):
    with get_connection() as conn:
        conn.execute("""
            UPDATE recurring_transactions
            SET active = ?
            WHERE id = ? AND user_id = ?
        """, (1 if active else 0, schedule_id, user_id))


def delete_recurring_transaction(schedule_id, user_id):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM recurring_transactions
            WHERE id = ? AND user_id = ?
        """, (schedule_id, user_id))
