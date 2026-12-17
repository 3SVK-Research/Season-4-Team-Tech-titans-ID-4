
"""
Equipment Health - Database Management

Handles:
- Database initialization
- Equipment registration
- Sensor reading storage
- Maintenance history
- Data retrieval
"""

import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime


class Database:

    def __init__(self, db_path="equipment_health.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize_database()

    def get_connection(self):
        return sqlite3.connect(str(self.db_path))

    def initialize_database(self):

        with self.get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS equipment (
                    equipment_id TEXT PRIMARY KEY,
                    equipment_name TEXT NOT NULL,
                    equipment_type TEXT,
                    location TEXT,
                    created_at TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sensor_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipment_id TEXT,
                    timestamp TEXT,
                    temperature REAL,
                    vibration REAL,
                    rpm REAL,
                    pressure REAL,
                    humidity REAL,
                    health_status TEXT,
                    health_score REAL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS maintenance_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipment_id TEXT,
                    maintenance_type TEXT,
                    description TEXT,
                    maintenance_date TEXT,
                    status TEXT
                )
            """)

            conn.commit()

    # ----------------------------------
    # EQUIPMENT MANAGEMENT
    # ----------------------------------

    def add_equipment(self, equipment):

        with self.get_connection() as conn:

            conn.execute("""
                INSERT OR REPLACE INTO equipment
                (equipment_id, equipment_name, equipment_type,
                 location, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                equipment["equipment_id"],
                equipment["equipment_name"],
                equipment.get("equipment_type", ""),
                equipment.get("location", ""),
                equipment.get(
                    "created_at",
                    datetime.now().isoformat()
                )
            ))

            conn.commit()

    def get_all_equipment(self):

        with self.get_connection() as conn:

            return pd.read_sql_query(
                "SELECT * FROM equipment",
                conn
            )

    def get_equipment(self, equipment_id):

        with self.get_connection() as conn:

            return pd.read_sql_query(
                "SELECT * FROM equipment WHERE equipment_id = ?",
                conn,
                params=(equipment_id,)
            )

    # ----------------------------------
    # SENSOR DATA MANAGEMENT
    # ----------------------------------

    def save_sensor_reading(self, reading):

        with self.get_connection() as conn:

            conn.execute("""
                INSERT INTO sensor_readings (
                    equipment_id,
                    timestamp,
                    temperature,
                    vibration,
                    rpm,
                    pressure,
                    humidity,
                    health_status,
                    health_score
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                reading.get("equipment_id"),
                reading.get("timestamp", datetime.now().isoformat()),
                reading.get("temperature"),
                reading.get("vibration"),
                reading.get("rpm"),
                reading.get("pressure"),
                reading.get("humidity"),
                reading.get("health_status"),
                reading.get("health_score")
            ))

            conn.commit()

    def get_sensor_readings(self, equipment_id=None):

        query = "SELECT * FROM sensor_readings"
        params = ()

        if equipment_id:
            query += " WHERE equipment_id = ?"
            params = (equipment_id,)

        query += " ORDER BY timestamp DESC"

        with self.get_connection() as conn:

            return pd.read_sql_query(
                query,
                conn,
                params=params
            )

    def get_latest_reading(self, equipment_id):

        with self.get_connection() as conn:

            return pd.read_sql_query(
                """
                SELECT * FROM sensor_readings
                WHERE equipment_id = ?
                ORDER BY timestamp DESC
                LIMIT 1
                """,
                conn,
                params=(equipment_id,)
            )

    # ----------------------------------
    # MAINTENANCE HISTORY
    # ----------------------------------

    def add_maintenance_record(self, record):

        with self.get_connection() as conn:

            conn.execute("""
                INSERT INTO maintenance_history (
                    equipment_id,
                    maintenance_type,
                    description,
                    maintenance_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                record.get("equipment_id"),
                record.get("maintenance_type"),
                record.get("description"),
                record.get(
                    "maintenance_date",
                    datetime.now().isoformat()
                ),
                record.get("status", "Completed")
            ))

            conn.commit()

    def get_maintenance_history(self, equipment_id=None):

        query = "SELECT * FROM maintenance_history"
        params = ()

        if equipment_id:
            query += " WHERE equipment_id = ?"
            params = (equipment_id,)

        query += " ORDER BY maintenance_date DESC"

        with self.get_connection() as conn:

            return pd.read_sql_query(
                query,
                conn,
                params=params
            )

    # ----------------------------------
    # DATABASE UTILITIES
    # ----------------------------------

    def clear_sensor_readings(self):

        with self.get_connection() as conn:

            conn.execute("DELETE FROM sensor_readings")
            conn.commit()

    def get_database_summary(self):

        with self.get_connection() as conn:

            equipment_count = conn.execute(
                "SELECT COUNT(*) FROM equipment"
            ).fetchone()[0]

            reading_count = conn.execute(
                "SELECT COUNT(*) FROM sensor_readings"
            ).fetchone()[0]

            maintenance_count = conn.execute(
                "SELECT COUNT(*) FROM maintenance_history"
            ).fetchone()[0]

        return {
            "total_equipment": equipment_count,
            "total_sensor_readings": reading_count,
            "total_maintenance_records": maintenance_count
        }
