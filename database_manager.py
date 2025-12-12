import sqlite3
import datetime

class DatabaseManager:
    """Handles connection and operations for the SQLite database."""
    def __init__(self, db_name='time_tracker.db'):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_table()

    def _connect(self):
        """Establishes a connection to the SQLite database."""
        # Use check_same_thread=False for safety if QTimer causes threading issues, 
        # but typically not necessary for a simple application like this.
        self.conn = sqlite3.connect(self.db_name) 
        self.cursor = self.conn.cursor()

    def _create_table(self):
        """Creates the 'logs' table if it doesn't exist."""
        sql = """
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_name TEXT NOT NULL,
            start_time TEXT NOT NULL,
            stop_time TEXT NOT NULL,
            duration_seconds REAL NOT NULL
        );
        """
        self.cursor.execute(sql)
        self.conn.commit()

    def save_log(self, task_name, start_time, stop_time, duration_seconds):
        """Inserts a new log entry into the database."""
        sql = """
        INSERT INTO logs (task_name, start_time, stop_time, duration_seconds)
        VALUES (?, ?, ?, ?)
        """
        self.cursor.execute(sql, (task_name, start_time, stop_time, duration_seconds))
        self.conn.commit()

    def get_all_logs(self):
        """Fetches all entries from the logs table, ordered by stop time (newest first)."""
        sql = "SELECT task_name, start_time, stop_time, duration_seconds FROM logs ORDER BY stop_time DESC"
        self.cursor.execute(sql)
        return self.cursor.fetchall()

    def close(self):
        """Closes the database connection."""
        if self.conn:
            self.conn.close()
