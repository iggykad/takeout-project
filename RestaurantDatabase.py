"""Restaurant database class for remotely grabbing data"""
from config import *
import psycopg2
from typing import Any

class RestaurantDatabase:
    """Connection to database that grabs data"""

    def __init__(self):
        """Default constructor that runs when creating a new object. Grandma"""

        self.connection: psycopg2.connection = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT            
        )

    def close(self) -> None:
        self.connection.close()

    def fetch_all(self, sql: str, params=None) -> list[tuple[Any, ...]]:
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
                rows = cursor.fetchall()
            self.connection.commit()
            return rows
        except Exception:
            self.connection.rollback()
            raise

    def fetch_one(self, sql: str, params = None) -> tuple[Any, ...]:
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
                row = cursor.fetchone()
            self.connection.commit()
            return row
        except Exception:
            self.connection.rollback()
            raise

    def execute(self, sql: str, params = None) -> None: 
        """Changes data and saves changes"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise