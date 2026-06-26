import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "study_pulse.db")

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Returns rows as dictionary-like objects
    return conn

def init_db():
    """Initializes the database schema if tables do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Table for Alarms and Reminders
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alarms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            alarm_time TEXT NOT NULL,       -- Stored as 'YYYY-MM-DD HH:MM:SS'
            is_triggered INTEGER DEFAULT 0,  -- 0 = Active, 1 = Triggered
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 2. Table for Weekly Recurring Study Timetable
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            day_of_week TEXT NOT NULL,      -- e.g., 'Monday', 'Tuesday'
            start_time TEXT NOT NULL,       -- Stored as 'HH:MM' (24-hour format)
            end_time TEXT NOT NULL,         -- Stored as 'HH:MM' (24-hour format)
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 3. Table for Chat Logs (to let the agent remember recent context)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,             -- 'user' or 'agent'
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

# --- ALARMS HELPERS ---
def add_alarm(message, alarm_time):
    """Inserts a new alarm into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO alarms (message, alarm_time) VALUES (?, ?)",
        (message, alarm_time)
    )
    conn.commit()
    conn.close()

def get_active_alarms():
    """Fetches all alarms that are active (not yet triggered)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alarms WHERE is_triggered = 0 ORDER BY alarm_time ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def mark_alarm_triggered(alarm_id):
    """Marks an alarm as triggered/fired."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE alarms SET is_triggered = 1 WHERE id = ?", (alarm_id,))
    conn.commit()
    conn.close()

def delete_alarm(alarm_id):
    """Deletes an alarm from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM alarms WHERE id = ?", (alarm_id,))
    conn.commit()
    conn.close()

# --- SCHEDULES HELPERS ---
def add_schedule(subject, day_of_week, start_time, end_time):
    """Inserts a new study schedule session."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO schedules (subject, day_of_week, start_time, end_time) VALUES (?, ?, ?, ?)",
        (subject, day_of_week.capitalize(), start_time, end_time)
    )
    conn.commit()
    conn.close()

def get_schedules():
    """Fetches the full weekly timetable."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM schedules ORDER BY day_of_week, start_time ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def delete_schedule(schedule_id):
    """Removes a schedule item."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM schedules WHERE id = ?", (schedule_id,))
    conn.commit()
    conn.close()

# --- CHAT HISTORY HELPERS ---
def save_chat_message(role, message):
    """Saves a conversation turn to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_history (role, message) VALUES (?, ?)",
        (role, message)
    )
    conn.commit()
    conn.close()

def get_recent_chat(limit=10):
    """Retrieves recent conversation log."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT role, message FROM chat_history ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    # Reverse to keep chronological order
    return [{"role": row["role"], "message": row["message"]} for row in reversed(rows)]

# Initialize DB on script run
if __name__ == "__main__":
    init_db()
