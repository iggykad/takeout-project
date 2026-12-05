import psycopg2
import tkinter as tk
from order_states import allowed
from config import *
from datetime import date
#from tabs import Tab
from tkinter import Event, messagebox, ttk
from dataclasses import dataclass
from types import TracebackType

class RestaurantDatabase:
    def __init__(self) -> None:
        self.connection = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT            
        )

    def close(self) -> None:
        self.connection.close()

    def fetch_all(self, sql: str, params: tuple | None = None) -> list[tuple]:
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
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql, params)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
            
def get_menu_items(db: RestaurantDatabase) -> list[tuple]:
    return db.fetch_all("SELECT * FROM menu_items")

def get_customers(db: RestaurantDatabase) -> list[tuple]:
    return db.fetch_all("SELECT * FROM customers")

def find_customer(tel_no: str, db: RestaurantDatabase) -> tuple | None:
    return db.fetch_one("SELECT customer_id, customer_name FROM customers WHERE tel_no = %s", (tel_no,))


def get_active_orders(db: RestaurantDatabase) -> list[tuple]:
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
    row = db.fetch_one(
        """INSERT INTO orders (order_id, customer_id, order_date, is_delivery)
        VALUES ((SELECT MAX(order_id) + 1 FROM orders), %s, CURRENT_DATE, %s) RETURNING order_id""",
        (customer_id, is_delivery))
    return row[0]

def insert_customer(name: str, tel_no: str, db: RestaurantDatabase) -> int:
    row = db.fetch_one(
        "INSERT INTO customers (customer_name, tel_no) VALUES (%s, %s) RETURNING customer_id",
        (name, tel_no))
    return row[0]

def item_save(order_id: int, item_id: int, quantity: int, db: RestaurantDatabase) -> None:
    db.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (%s, %s, %s)", (order_id, item_id, quantity))

def update_order_status(order_id: int, new_status: str, db: RestaurantDatabase) -> None:
    db.execute("UPDATE orders SET status = %s WHERE order_id = %s", (new_status, order_id))

def error_message(error_type: type[BaseException], message: BaseException, error_trace: TracebackType) -> None:
    messagebox.showerror("Something went wrong", f"{message}, {error_type}")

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

def set_row_colour(frame: tk.Frame, colour: str) -> None: 
    """changes background colour of a row"""

    frame.config(bg=colour)
    for child in frame.winfo_children():
        child.config(bg=colour)

def toggle_details(frame: tk.Frame, details: tk.Frame) -> None:
    """Opens detail panel if closed, closes it if it's open. Animation using grow_details and shrink_details"""

    if details.winfo_ismapped() == True:
        shrink_details(details, DETAILS_PANEL_HEIGHT)
    
    else:
        details.pack(fill="x", padx=DETAILS_PADDING, after=frame)
        details.config(height=1)
        grow_details(details, 1)

def grow_details(details: tk.Frame, height: int) -> None:
    """increases panel height, calls itself again after short delay until full height is reached"""

    details.config(height=height)
    if height < DETAILS_PANEL_HEIGHT:
        details.after(DETAILS_ANIMATION_DELAY, lambda: grow_details(details, height + ANIMATION_STEP))

def shrink_details(details: tk.Frame, height: int) -> None:
    """decreases panel height, calls itself again after short delay until minimum height is reached, then hides it"""

    details.config(height=height)
    if height > 1:
        details.after(DETAILS_ANIMATION_DELAY, lambda: shrink_details(details, height - ANIMATION_STEP))
    else:
        details.pack_forget()

def add_button_hover(button: tk.Button) -> None:
    """changes button colour upon hover, changes back when not hovering"""
    button.bind("<Enter>", lambda event: button.config(bg=ACCENT_COLOUR))
    button.bind("<Leave>", lambda event: button.config(bg=HOVER_COLOUR))

def look_up_customer(phone_box: tk.Entry, result_label: tk.Label, found_customer: dict, name_area: tk.Frame, db: RestaurantDatabase) -> None:
    """searches for a customer by tel_no"""

    tel_no = phone_box.get()
    found = find_customer(tel_no, db)
    if found: # if found, name is shown and new customer namebox is hidden
        result_label.config(text=found[1])
        found_customer["id"] = found[0]
        name_area.pack_forget()
    else: # if not found, "New customer" and a namebox are shown. 
        result_label.config(text="New customer")
        found_customer.clear()
        name_area.pack(anchor="w", after=result_label)

def open_new_order_form(orders_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """Opens a separate window to create a new order"""

    found_customer = {}
    
    form = tk.Toplevel(orders_scrollable_frame)
    form.title("New order")
    form.config(bg=BG_COLOUR)
    form.geometry(FORM_SIZE)
    tk.Label(form, text="NEW ORDER", bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_HEADING).pack(pady=(FORM_HEADING_PADDING))

    tk.Label(form, text="TEL. NO", bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY).pack(pady=FORM_LABEL_PADDING, anchor="w")
    phone_box = tk.Entry(form, font=FONT_BODY, bg=ROW_COLOUR, fg=TEXT_COLOUR, insertbackground=TEXT_COLOUR, relief="flat")
    phone_box.pack(pady=FORM_FIELD_PADDING)

    find_button = tk.Button(form, text="Find",
      command=lambda: look_up_customer(phone_box, result_label, found_customer, name_area, db),
      bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat",
      cursor="hand2", activebackground=HOVER_COLOUR)
    find_button.pack(pady=FORM_FIELD_PADDING, anchor="w")
    add_button_hover(find_button)

    result_label = tk.Label(form, text="", bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY)
    result_label.pack()

    name_area = tk.Frame(form, bg=BG_COLOUR)
    tk.Label(name_area, text="NAME (NEW CUSTOMERS)", bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY).pack(pady=FORM_LABEL_PADDING, anchor="w")
    name_box = tk.Entry(name_area, font=FONT_BODY, bg=ROW_COLOUR, fg=TEXT_COLOUR, insertbackground=TEXT_COLOUR, relief="flat")
    name_box.pack(pady=FORM_FIELD_PADDING)


    delivery_choice = tk.BooleanVar(value=True)
    tk.Label(form, text="TYPE", bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY).pack(pady=FORM_LABEL_PADDING, anchor="w")
    tk.Radiobutton(form, text="Delivery", variable=delivery_choice, value=True, bg=BG_COLOUR, fg=TEXT_COLOUR, selectcolor=ROW_COLOUR, font=FONT_BODY).pack(anchor="w")
    tk.Radiobutton(form, text="Pickup", variable=delivery_choice, value=False, bg=BG_COLOUR, fg=TEXT_COLOUR, selectcolor=ROW_COLOUR, font=FONT_BODY).pack(anchor="w")

    menu = get_menu_items(db)
    dish_names = [row[1] for row in menu]
    tk.Label(form, text="DISH", bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY).pack(pady=FORM_LABEL_PADDING, anchor="w")
    dish_picker = ttk.Combobox(form, values=dish_names, state="readonly")
    dish_picker.pack(pady=FORM_FIELD_PADDING, anchor="w")

    tk.Label(form, text="QUANTITY", bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY).pack(pady=FORM_LABEL_PADDING, anchor="w")
    quantity_box = tk.Spinbox(form, from_=1, to=MAX_QUANTITY, width=QUANTITY_BOX_WIDTH)
    quantity_box.pack(pady=FORM_FIELD_PADDING, anchor="w")

    create_button = tk.Button(form, text="Create order",
          command=lambda: create_order(delivery_choice, form, dish_picker, quantity_box, menu, found_customer, name_box, phone_box, orders_scrollable_frame, db),
          bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat",
          cursor="hand2", activebackground=HOVER_COLOUR)
    create_button.pack(pady=FORM_BUTTON_PADDING, anchor="w")
    add_button_hover(create_button)

def create_order(delivery_choice: tk.BooleanVar, form: tk.Toplevel, dish_picker: ttk.Combobox, quantity_box: tk.Spinbox, menu: list[tuple], found_customer: dict, name_box: tk.Entry, phone_box: tk.Entry, orders_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """Uses found customer (or saves a new one), saves order and chosen dish, refreshes the page and closes the form."""

    if not found_customer:
        tel_no = phone_box.get().strip()
        existing = find_customer(tel_no, db)
        if existing:
            found_customer["id"] = existing[0]
        else:
            name = name_box.get().strip()
            if name == "":
                messagebox.showwarning("No customer", "Find a customer by phone number first.")
                return
            found_customer["id"] = insert_customer(name, tel_no, db)


    customer_id = found_customer["id"]

    new_id = insert_order(customer_id, delivery_choice.get(), db)

    dish_position = dish_picker.current()
    quantity = int(quantity_box.get())

    if dish_position != -1:
        dish_id = menu[dish_position][0]
        item_save(new_id, dish_id, quantity, db)

    show_orders(orders_scrollable_frame, db)
    form.destroy()

    messagebox.showinfo("Order created", f"Order #{new_id:04d} created")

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

def main() -> None: 
    """Entry point of the program"""

    window = tk.Tk()
    window.title("Restaurant Manager Alpha")
    window.geometry(STARTING_SIZE)
    window.minsize(MIN_WIDTH, MIN_HEIGHT)
    window.maxsize(MAX_WIDTH, MAX_HEIGHT)
    window.state("zoomed")

    db = RestaurantDatabase() # main database

    style = ttk.Style()
    style.theme_use("default") # REQUIRED FOR COLOUR CUSTOMISATION

    # setting style for the notebook tabs at top of screen
    style.configure("TNotebook.Tab",
                    background = ROW_COLOUR,
                    foreground = TEXT_COLOUR,
                    padding = TAB_PADDING 
    )
    style.map("TNotebook.Tab",
            background = [("selected", HOVER_COLOUR)])

    # creates page title at top of screen
    title = tk.Label(text="Restaurant Manager ALPHA", font=FONT_HEADING, bg=BG_COLOUR, fg=TEXT_COLOUR)
    title.pack()

    # creates main notebook+tabs 
    main_notebook = ttk.Notebook(window)
    main_notebook.pack(fill="both", expand=True)

    menu_page = tk.Frame(main_notebook)
    customers_page = tk.Frame(main_notebook)
    orders_page = tk.Frame(main_notebook)
    completed_page = tk.Frame(main_notebook)

    main_notebook.add(menu_page, text="MENU")
    main_notebook.add(customers_page, text="CUSTOMERS")
    main_notebook.add(orders_page, text="ORDERS")
    main_notebook.add(completed_page, text="COMPLETED")

    # creates menu page
    menu_canvas = tk.Canvas(menu_page)
    menu_scrollbar = tk.Scrollbar(menu_page, width=SCROLLBAR_WIDTH_PX, command=menu_canvas.yview)
    menu_canvas.configure(yscrollcommand=menu_scrollbar.set, bg=BG_COLOUR)

    menu_scrollable_frame = tk.Frame(menu_canvas, bg=BG_COLOUR)
    menu_canvas.create_window((0, 0), window=menu_scrollable_frame, anchor="nw")
    menu_page.configure(bg=BG_COLOUR)

    menu_scrollable_frame.bind("<Configure>", lambda e: menu_canvas.configure(
        scrollregion=menu_canvas.bbox("all")
    ))

    menu_scrollbar.pack(side="right", fill="y")
    menu_canvas.pack(side="left", fill="both", expand = True)

    # creates customers page
    customers_canvas = tk.Canvas(customers_page)
    customers_scrollbar = tk.Scrollbar(customers_page, width=SCROLLBAR_WIDTH_PX, command=customers_canvas.yview)
    customers_canvas.configure(yscrollcommand=customers_scrollbar.set, bg=BG_COLOUR)

    customers_scrollable_frame = tk.Frame(customers_canvas, bg=BG_COLOUR)
    customers_canvas.create_window((0, 0), window=customers_scrollable_frame, anchor="nw")
    customers_page.configure(bg=BG_COLOUR)

    customers_scrollable_frame.bind("<Configure>", lambda e: customers_canvas.configure(
        scrollregion=customers_canvas.bbox("all")
    ))

    customers_scrollbar.pack(side="right", fill="y")
    customers_canvas.pack(side="left", fill="both", expand = True)

    # creates orders page
    orders_canvas = tk.Canvas(orders_page)
    orders_scrollbar = tk.Scrollbar(orders_page, width=SCROLLBAR_WIDTH_PX, command=orders_canvas.yview)
    orders_canvas.configure(yscrollcommand=orders_scrollbar.set, bg=BG_COLOUR)

    orders_scrollable_frame = tk.Frame(orders_canvas, bg=BG_COLOUR)
    orders_canvas.create_window((0, 0), window=orders_scrollable_frame, anchor="nw")
    orders_page.configure(bg=BG_COLOUR)

    new_order_button = tk.Button(orders_page, command=lambda: open_new_order_form(orders_scrollable_frame, db),
                                 text="+ New order", bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat", cursor="hand2") 
    new_order_button.pack(side="top", anchor="w", padx=ORDER_PADDING_X, pady=ORDER_PADDING_Y)
    add_button_hover(new_order_button)

    # creates column headers for orders page 
    HEADERS = ["ORDER", "CUSTOMER", "DATE", "TYPE", "STATUS", "TOTAL"] 

    header_frame = tk.Frame(orders_page, bg=BG_COLOUR)
    header_frame.pack(side="top", fill="x", padx=COLUMN_PADDING)

    for column, name in enumerate(HEADERS):
        header_cell = tk.Label(header_frame, text=name, bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY, anchor="w", padx=COLUMN_PADDING, width=COLUMN_WIDTHS[column])
        header_cell.grid(row=0, column=column, sticky="w")

    orders_scrollable_frame.bind("<Configure>", lambda e: orders_canvas.configure(
        scrollregion=orders_canvas.bbox("all")
    ))

    orders_scrollbar.pack(side="right", fill="y")
    orders_canvas.pack(side="left", fill="both", expand = True)

    # creates completed orders page
    completed_canvas = tk.Canvas(completed_page)
    completed_scrollbar = tk.Scrollbar(completed_page, width=SCROLLBAR_WIDTH_PX, command=completed_canvas.yview)
    completed_canvas.configure(yscrollcommand=completed_scrollbar.set, bg=BG_COLOUR)

    completed_scrollable_frame = tk.Frame(completed_canvas, bg=BG_COLOUR)
    completed_canvas.create_window((0, 0), window=completed_scrollable_frame, anchor="nw")
    completed_page.configure(bg=BG_COLOUR)

    completed_scrollable_frame.bind("<Configure>", lambda e: completed_canvas.configure(
        scrollregion=completed_canvas.bbox("all")
    ))

    completed_scrollbar.pack(side="right", fill="y")
    completed_canvas.pack(side="left", fill="both", expand = True)

    def on_tab_change(event: Event) -> None: # this function finds the number of the currently opened tab, and runs its matching function from TAB_ACTIONS
            
        TAB_ACTIONS = {
            0: show_menu,
            1: show_customers,
            2: show_orders,
            3: show_completed
            }

        TAB_FRAMES = {
            0: menu_scrollable_frame,
            1: customers_scrollable_frame,
            2: orders_scrollable_frame,
            3: completed_scrollable_frame
        }
        
        selected = main_notebook.index(main_notebook.select())

        choose_tab = TAB_ACTIONS[selected]
        choose_frame = TAB_FRAMES[selected]
        choose_tab(choose_frame, db) # runs the currently selected tab's show_ function 
        
    def close_app() -> None:
        db.close()
        window.destroy()
        
    main_notebook.bind("<<NotebookTabChanged>>", on_tab_change)

    window.report_callback_exception = error_message
    window.protocol("WM_DELETE_WINDOW", close_app)
    window.mainloop()

if __name__ == "__main__":
    main()