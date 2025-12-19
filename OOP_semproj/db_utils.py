# Database Utility Module - provides shared database connection utilities and constants used across the HR Management System
import sqlite3

# Database file name used throughout the application
DB_NAME = "Company.db"
# Database connection timeout in seconds (prevents database locks from concurrent access)
DB_TIMEOUT = 10.0

# Creates and returns a database connection with timeout configuration
# Establishes a connection to the SQLite database with proper timeout settings and sets a busy timeout to handle concurrent access gracefully
def _connect():
    conn = sqlite3.connect(DB_NAME, timeout=DB_TIMEOUT)
    conn.execute("PRAGMA busy_timeout = 10000")  # 10 second busy timeout
    cur = conn.cursor()
    return conn, cur


