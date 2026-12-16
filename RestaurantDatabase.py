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


def get_menu_items(db: RestaurantDatabase) -> list[tuple[Any, ...]]:
    """returns the data from menu_items table"""
    return db.fetch_all("SELECT * FROM menu_items")

def find_customer(tel_no: str, db: RestaurantDatabase) -> tuple | None:
    """returns a customer's values based on a telephone number"""
    return db.fetch_one("SELECT customer_id, customer_name FROM customers WHERE tel_no = %s", (tel_no,))

def insert_order(customer_id: int, is_delivery: bool, db: RestaurantDatabase) -> int:
    """adds a new order into a database with customer_id and delivery type"""
    row = db.fetch_one(
        """INSERT INTO orders (order_id, customer_id, order_date, is_delivery)
        VALUES ((SELECT MAX(order_id) + 1 FROM orders), %s, CURRENT_DATE, %s) RETURNING order_id""",
        (customer_id, is_delivery))
    return row[0]

def insert_customer(name: str, tel_no: str, db: RestaurantDatabase) -> int:
    """adds a new customer with name and telephone number"""
    row = db.fetch_one(
        "INSERT INTO customers (customer_name, tel_no) VALUES (%s, %s) RETURNING customer_id",
        (name, tel_no))
    return row[0] # makes the typehint an int

def item_save(order_id: int, item_id: int, quantity: int, db: RestaurantDatabase) -> None:
    """inserts items chosen during new order creation into order_items table"""
    db.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (%s, %s, %s)", (order_id, item_id, quantity))