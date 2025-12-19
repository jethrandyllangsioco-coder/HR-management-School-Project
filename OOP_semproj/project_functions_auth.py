import sqlite3
import hashlib

# Import shared database utilities
from db_utils import _connect, DB_NAME

current_user = None

ADMIN_USERNAME = "admin_jeth"
ADMIN_PASSWORD = "password"

user_creation = "Allowit"

# Initializes the users table in the database
def _init_users_table():
    conn, cur = _connect()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

_init_users_table()

# Hashes a password using SHA-256 for secure storage
def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# Authenticates user credentials against admin account or user database
def authenticate(username: str, password: str) -> bool:
    global current_user
    # Check admin credentials first
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        current_user = username
        return True
    # Check user table
    conn, cur = _connect()
    password_hash = _hash_password(password)
    cur.execute("SELECT user_id FROM users WHERE username=? AND password_hash=?", (username, password_hash))
    result = cur.fetchone()
    conn.close()
    if result:
        current_user = username
        return True
    return False

# Checks if a user is currently authenticated
def is_authenticated() -> bool:
    return current_user is not None

# Creates a new user with encrypted password in the database
def create_user(username: str, password: str) -> bool:
    try:
        conn, cur = _connect()
        password_hash = _hash_password(password)
        cur.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False  # Username already exists
    except Exception:
        return False

# Retrieves all users from the database with their encrypted passwords
def get_all_users():
    conn, cur = _connect()
    cur.execute("SELECT username, password_hash FROM users ORDER BY username")
    rows = cur.fetchall()
    conn.close()
    return [{"username": r[0], "password_hash": r[1]} for r in rows]

# Deletes a user from the database by username
def delete_user(username: str) -> bool:
    try:
        conn, cur = _connect()
        cur.execute("DELETE FROM users WHERE username=?", (username,))
        conn.commit()
        deleted = cur.rowcount > 0
        conn.close()
        return deleted
    except Exception:
        return False

# Returns the currently logged in user or "Unknown" if no user is logged in
def get_current_user():
    return current_user or "Unknown"

# Checks if the current user is the admin user
def is_admin():
    return current_user == ADMIN_USERNAME
