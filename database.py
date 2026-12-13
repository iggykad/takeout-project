"""Database connection class and all SQL queries used by the app."""
import psycopg2
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


class RestaurantDatabase:
    """Holds the database connection and runs SQL queries on it"""

    def __init__(self) -> None:
        """connect to database using config settings"""
        self.connection = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT            
        )

    def close(self) -> None:
        """close database connection"""
        self.connection.close()

    def fetch_all(self, sql: str, params: tuple | None = None) -> list[tuple]:
        """run a query and return all matching rows"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
                rows = cursor.fetchall()
            self.connection.commit()
            return rows
        except Exception:
            self.connection.rollback()
            raise

    def fetch_one(self, sql: str, params: tuple | None = None) -> tuple | None:
        """Runs a query and returns the first matching row, or None."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
                row = cursor.fetchone()
            self.connection.commit()
            return row
        except Exception:
            self.connection.rollback()
            raise

    def execute(self, sql: str, params: tuple | None = None) -> None:
        """Runs a query that changes data but returns nothing."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
            
def get_menu_items(db: RestaurantDatabase) -> list[tuple]:
    """return every menu item"""
    return db.fetch_all("SELECT * FROM menu_items")

def get_customers(db: RestaurantDatabase) -> list[tuple]:
    """return every customer"""
    return db.fetch_all("SELECT * FROM customers")

def find_customer(tel_no: str, db: RestaurantDatabase) -> tuple | None:
    """find a customer by phone number, returns None if not found"""
    return db.fetch_one("SELECT customer_id, customer_name FROM customers WHERE tel_no = %s", (tel_no,))


def get_active_orders(db: RestaurantDatabase) -> list[tuple]:
    """Returns all orders that aren't finished, with their total and customer name."""
    return db.fetch_all(
            """SELECT orders.*, totals.total, customers.customer_name
            FROM orders
            LEFT JOIN (
                SELECT order_items.order_id, SUM(menu_items.price * order_items.quantity) AS total
                FROM order_items
                JOIN menu_items ON order_items.item_id = menu_items.item_id
                GROUP BY order_items.order_id
            ) AS totals ON orders.order_id = totals.order_id
            JOIN customers ON orders.customer_id = customers.customer_id
            WHERE orders.status NOT IN ('delivered', 'picked_up')
            ORDER BY orders.order_date DESC
            """)

def get_completed_orders(db: RestaurantDatabase) -> list[tuple]:
    """returns all finished orders (delivered or picked up) as well as the order total"""
    return db.fetch_all(
                    """SELECT orders.*, totals.total
                    FROM orders
                    LEFT JOIN (
                        SELECT order_items.order_id, SUM(menu_items.price * order_items.quantity) AS total
                        FROM order_items
                        JOIN menu_items ON order_items.item_id = menu_items.item_id
                        GROUP BY order_items.order_id
                    ) AS totals ON orders.order_id = totals.order_id
                    WHERE orders.status IN ('delivered', 'picked_up')
                    ORDER BY orders.order_id
                    """)

def insert_order(customer_id: int, is_delivery: bool, db: RestaurantDatabase) -> int:
    """Saves a new order and returns its new order_id."""
    row = db.fetch_one(
        """INSERT INTO orders (order_id, customer_id, order_date, is_delivery)
        VALUES ((SELECT MAX(order_id) + 1 FROM orders), %s, CURRENT_DATE, %s) RETURNING order_id""",
        (customer_id, is_delivery))
    if row is None:
        raise RuntimeError("Insert couldn't return an id")
    return row[0]

def insert_customer(name: str, tel_no: str, db: RestaurantDatabase) -> int:
    """Saves a new customer and returns their new customer_id."""
    row = db.fetch_one(
        "INSERT INTO customers (customer_name, tel_no) VALUES (%s, %s) RETURNING customer_id",
        (name, tel_no))
    if row is None:
            raise RuntimeError("Insert couldn't return an id")
    return row[0]

def item_save(order_id: int, item_id: int, quantity: int, db: RestaurantDatabase) -> None:
    """Saves one dish and its quantity to an order."""
    db.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (%s, %s, %s)", (order_id, item_id, quantity))

def update_order_status(order_id: int, new_status: str, db: RestaurantDatabase) -> None:
    """Changes an order's status."""
    db.execute("UPDATE orders SET status = %s WHERE order_id = %s", (new_status, order_id))