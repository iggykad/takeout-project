"""Custom data types for rows pulled from the database."""
from dataclasses import dataclass
from datetime import date

@dataclass
class Order:
    """data type for orders pulled from the database"""
    order_id: int
    customer_id: int
    order_date: date
    is_delivery: bool
    status: str
    total: float
    customer_name: str | None = None