"""Functions that fill each notebook tab with data from the database."""

import tkinter as tk
from tkinter import messagebox
from order_states import allowed
from database import RestaurantDatabase, get_menu_items, get_customers, get_active_orders, get_completed_orders
from database import update_order_status
from models import Order
from ui_helpers import toggle_details, set_row_colour, add_button_hover
from config import *

"""class Tab:

    tabs = ttk.Notebook(window)
    tabs.pack(fill="both", expand=True)

    menu_tab = tk.Frame(tabs)

    customers_tab = tk.Frame(tabs)

    orders_tab = tk.Frame(tabs)

    completed_tab = tk.Frame(tabs)

    tabs.add(menu_tab, text="MENU")
    tabs.add(customers_tab, text="CUSTOMERS")
    tabs.add(orders_tab, text="ORDERS")
    tabs.add(completed_tab, text="COMPLETED ORDERS")"""

def show_menu(menu_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """Clears menu page, fills it with current menu items from database"""

    for widget in menu_scrollable_frame.winfo_children():
            widget.destroy()

    results = get_menu_items(db)

    for row in results:
        label = tk.Label(menu_scrollable_frame, text=f"{row[1]} | £{row[2]} | {row[3]}", bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY,)
        label.pack(anchor="w")

def show_customers(customers_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None: 
    """Clears customers page, fills it with customer data from database"""

    for widget in customers_scrollable_frame.winfo_children():
        widget.destroy()

    results = get_customers(db)

    for row in results:
        label = tk.Label(customers_scrollable_frame, text=f"{row[1]} | {row[2]} | {row[3]}", bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY)
        label.pack(anchor="w")


def advance_order(order_id: int, order_status: str, is_delivery: bool, orders_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None: 
    """This advances the order stage, saves it, refreshes the page and shows a message if the order is complete"""

    if not allowed[order_status]:
        print("finished order")
        return
    
    new_status = allowed[order_status][0]

    if order_status == 'ready' and not is_delivery:
        new_status = 'picked_up'

    update_order_status(order_id, new_status, db)

    show_orders(orders_scrollable_frame, db)
    orders_scrollable_frame.update()
    if new_status in ('picked_up', 'delivered'):
        messagebox.showinfo("Order update", f"Order #{order_id:04d} complete")

def show_orders(orders_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """clears orders page and builds one clickable row per active order. When clicked, a button to advance status and a details panel are displayed"""

    for widget in orders_scrollable_frame.winfo_children():
        widget.destroy()

    results = get_active_orders(db) #list of all active orders
    
    for row in results:

        order = Order(*row) # hands 7 values to Order one by one in sequence.

        frame = tk.Frame(orders_scrollable_frame, bg=ROW_COLOUR, cursor="hand2")
        frame.pack(fill="x", padx=ORDER_ROW_SPACING_X, pady=ORDER_ROW_SPACING_Y)
        order_options = tk.Frame(orders_scrollable_frame, bg=HOVER_COLOUR, height=DETAILS_PANEL_HEIGHT)
        order_options.pack_propagate(False)
        total = order.total or 0
        options_label = tk.Label(order_options, text=f"{'Delivery' if order.is_delivery else 'Pickup'} | {order.status} | Total: £{total}", bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY)
        options_label.pack()

        values = [
            f"#{order.order_id:04d}",
            order.customer_name,
            order.order_date,
            'Delivery' if order.is_delivery else 'Pickup',
            order.status,
            f"£{total}",
        ]

        cells = []
        for column, value in enumerate(values):
            cell = tk.Label(frame, text=value, bg=ROW_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, anchor="w", padx=CELL_PADDING_X, pady=CELL_PADDING_Y, cursor="hand2", width=COLUMN_WIDTHS[column])
            cell.grid(row=0, column=column, sticky="w")
            cells.append(cell)

        # current row frame is stored, so that each row displays its own details panel
        for widget in [frame] + cells:
            widget.bind("<Button-1>", lambda event, f=frame, d=order_options: toggle_details(f, d))
            widget.bind("<Enter>", lambda event, f=frame: set_row_colour(f, HOVER_COLOUR))
            widget.bind("<Leave>", lambda event, f=frame: set_row_colour(f, ROW_COLOUR))
      

        # same as above, stores order_id, status and is_delivery bool
        button = tk.Button(order_options, 
                           text=">> Progress order status >>", 
                           command=lambda order_id = order.order_id, order_status = order.status, is_delivery = order.is_delivery: 
                           advance_order(order_id, order_status, is_delivery, orders_scrollable_frame, db), bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat", cursor="hand2", activebackground=HOVER_COLOUR
                           )
        
        button.pack(anchor="center")
        add_button_hover(button)

def show_completed(completed_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """clears completed orders page and fills it with finished orders."""

    for widget in completed_scrollable_frame.winfo_children():
        widget.destroy()

    results = get_completed_orders(db)

    for row in results:
            order = Order(*row)
            label = tk.Label(completed_scrollable_frame, text=f"Order #{order.order_id:04d} | {order.order_date} | {'Delivery' if order.is_delivery else 'Pickup'} | Total: £{order.total or 0}" , bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY)
            label.pack(anchor="w")