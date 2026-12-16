import tkinter as tk
from config import *
from datetime import date
from tkinter import Event, messagebox, ttk
from RestaurantDatabase import RestaurantDatabase, Any, get_menu_items
from types import TracebackType
from order_states import allowed
from order_form import add_button_hover, OrderForm

def get_customers(db: RestaurantDatabase) -> list[tuple[Any, ...]]:
    """returns the data from customers table"""
    return db.fetch_all("SELECT * FROM customers")

def get_active_orders(db: RestaurantDatabase) -> list[tuple[Any, ...]]:
    """returns the active_orders from the database"""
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

def get_completed_orders(db: RestaurantDatabase) -> list[tuple[Any, ...]]:
    """returns the completed orders from the database"""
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

def update_order_status(order_id: int, new_status: str, db: RestaurantDatabase) -> None:
    """function to progress an order status"""
    db.execute("UPDATE orders SET status = %s WHERE order_id = %s", (new_status, order_id))

def error_message(error_type: type[BaseException], message: BaseException, error_trace: TracebackType | None) -> None: 
    messagebox.showerror("Something went wrong", f"{message}, {error_type}, {error_trace}")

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
    """sets background colour of a row"""

    frame.config(bg=colour)
    for child in frame.winfo_children():
        if isinstance(child, tk.Label):
            child.config(bg=colour)

def toggle_details(frame: tk.Frame, details: tk.Frame) -> None:
    """Opens detail panel if closed, closes it if it's open. Animation using grow_details and shrink_details"""

    if details.winfo_ismapped() == True:
        shrink_details(details, 90)
    
    else:
        details.pack(fill="x", padx=10, after=frame)
        details.config(height=1)
        grow_details(details, 1)

def grow_details(details: tk.Frame, height: int) -> None:
    """increases panel height, calls itself again after 10ms until full height is reached"""

    details.config(height=height)
    if height < 90:
        details.after(10, lambda: grow_details(details, height + ANIMATION_STEP))

def shrink_details(details: tk.Frame, height: int) -> None:
    """decreases panel height, calls itself again after 10ms until minimum height is reached, then hides it"""

    details.config(height=height)
    if height > 1:
        details.after(10, lambda: shrink_details(details, height - ANIMATION_STEP))
    else:
        details.pack_forget()

class Order:
    """data type for orders pulled from the database"""
    order_id: int
    customer_id: int
    order_date: date
    is_delivery: bool
    status_delivery: str

def show_orders(orders_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """clears orders page and builds one clickable row per active order. When clicked, a button to advance status and a details panel are displayed"""

    for widget in orders_scrollable_frame.winfo_children():
        widget.destroy()

    results = get_active_orders(db) #list of all active orders

    #0 = order_id 
    #1 = customer_id
    #2 = order_date
    #3 = is_delivery
    #4 = status
    #5 = total
    #6 = customer_name
    
    for row in results:

        frame = tk.Frame(orders_scrollable_frame, bg=ROW_COLOUR, cursor="hand2")
        frame.pack(fill="x", padx=10, pady=4)
        order_options = tk.Frame(orders_scrollable_frame, bg=HOVER_COLOUR, height=90)
        order_options.pack_propagate(False)
        total = row[5] or 0
        options_label = tk.Label(order_options, text=f"{'Delivery' if row[3] else 'Pickup'} | {row[4]} | Total: £{total}", bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY)
        options_label.pack()

        values = [
            f"#{row[0]:04d}",
            row[6],
            row[2],
            'Delivery' if row[3] else 'Pickup',
            row[4],
            f"£{total}",
        ]

        cells = []
        for column, value in enumerate(values):
            cell = tk.Label(frame, text=value, bg=ROW_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, anchor="w", padx=10, pady=8, cursor="hand2", width=COLUMN_WIDTHS[column])
            cell.grid(row=0, column=column, sticky="w")
            cells.append(cell)

        # current row frame is stored, so that each row displays its own details panel
        for widget in [frame] + cells:
            widget.bind("<Button-1>", lambda event, f=frame, d=order_options: toggle_details(f, d)) # TODO lambda fix all 3 binds.
            widget.bind("<Enter>", lambda event, f=frame: set_row_colour(f, HOVER_COLOUR))
            widget.bind("<Leave>", lambda event, f=frame: set_row_colour(f, ROW_COLOUR))
      
        # same as above, stores order_id, status and is_delivery bool
        button = tk.Button(order_options, 
                           text=">> Progress order status >>", 
                           command=lambda order_id = row[0], order_status = row[4], is_delivery = row[3]: # TODO lambda fix.
                           advance_order(order_id, order_status, is_delivery, orders_scrollable_frame, db), bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat", cursor="hand2", activebackground=HOVER_COLOUR
                           )
        
        button.pack(anchor="center")
        add_button_hover(button)

def show_completed(completed_scrollable_frame: tk.Frame, db: RestaurantDatabase) -> None:
    """clears completed orders page and fills it with finished orders. """

    for widget in completed_scrollable_frame.winfo_children():
        widget.destroy()

    results = get_completed_orders(db)

    for row in results:
            label = tk.Label(completed_scrollable_frame, text=f"Order #{row[0]:04d} | {row[2]} | {'Delivery' if row[3] else 'Pickup'} | Total: £{row[5]}", bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY)
            label.pack(anchor="w")

def on_tab_change(event: Event, frames: dict[int, tk.Frame], db: RestaurantDatabase) -> None:
    """this function finds the number of the currently opened tab, and runs its matching function from TAB_ACTIONS"""
        
    TAB_ACTIONS = {
        0: show_menu,
        1: show_customers,
        2: show_orders,
        3: show_completed
        }
    
    selected = event.widget.index(event.widget.select())

    choose_tab = TAB_ACTIONS[selected]
    choose_frame = frames[selected]

    choose_tab(choose_frame, db) # runs the currently selected tab's show_ function 
    
def close_app(db: RestaurantDatabase, window: tk.Tk) -> None:
    db.close()
    window.destroy()

def main() -> None: 
    """Entry point of the program"""

    window = tk.Tk()
    window.title("Restaurant Manager Alpha")
    window.geometry(STARTING_SIZE)
    window.minsize(MIN_WIDTH, MIN_HEIGHT)
    window.maxsize(MAX_WIDTH, MAX_HEIGHT)
    window.state("zoomed")

    db = RestaurantDatabase() # main database

    def on_wheel(event, canvas):

        if event.num == 4:       
            step = -1

        elif event.num == 5:
            step = 1

        else:   
            step = -1 if event.delta > 0 else 1

        canvas.yview_scroll(step, "units")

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
    
    menu_scrollable_frame.bind("<MouseWheel>", on_wheel)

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

    customers_scrollable_frame.bind("<MouseWheel>", on_wheel)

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

    def refresh_orders() -> None:
        show_orders(orders_scrollable_frame, db)
    
    orders_scrollable_frame.bind("<MouseWheel>", on_wheel)

    new_order_button = tk.Button(orders_page, command=lambda: OrderForm(orders_scrollable_frame, db, refresh_orders),
                                 text="+ New order", bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat", cursor="hand2") 
    new_order_button.pack(side="top", anchor="w", padx=ORDER_PADDING_X, pady=ORDER_PADDING_Y)
    add_button_hover(new_order_button)

    orders_scrollable_frame.bind("<Configure>", lambda e: orders_canvas.configure(
        scrollregion=orders_canvas.bbox("all")
    ))
    
    HEADERS = ["ORDER", "CUSTOMER", "DATE", "TYPE", "STATUS", "TOTAL"] # creates column headers for orders page 

    header_frame = tk.Frame(orders_page, bg=BG_COLOUR)
    header_frame.pack(side="top", fill="x", padx=COLUMN_PADDING)

    for column, name in enumerate(HEADERS):
        header_cell = tk.Label(header_frame, text=name, bg=BG_COLOUR, fg=ACCENT_COLOUR, font=FONT_BODY, anchor="w", padx=COLUMN_PADDING, width=COLUMN_WIDTHS[column])
        header_cell.grid(row=0, column=column, sticky="w")

    orders_scrollbar.pack(side="right", fill="y")
    orders_canvas.pack(side="left", fill="both", expand = True)

    # creates completed orders page
    completed_canvas = tk.Canvas(completed_page)
    completed_scrollbar = tk.Scrollbar(completed_page, width=SCROLLBAR_WIDTH_PX, command=completed_canvas.yview)
    completed_canvas.configure(yscrollcommand=completed_scrollbar.set, bg=BG_COLOUR)

    completed_scrollable_frame = tk.Frame(completed_canvas, bg=BG_COLOUR)
    completed_canvas.create_window((0, 0), window=completed_scrollable_frame, anchor="nw")
    completed_page.configure(bg=BG_COLOUR)

    completed_scrollable_frame.bind("<MouseWheel>", on_wheel)

    completed_scrollable_frame.bind("<Configure>", lambda e: completed_canvas.configure(
        scrollregion=completed_canvas.bbox("all")
    ))

    completed_scrollbar.pack(side="right", fill="y")
    completed_canvas.pack(side="left", fill="both", expand = True)

    tab_frames = {
            0: menu_scrollable_frame,
            1: customers_scrollable_frame,
            2: orders_scrollable_frame,
            3: completed_scrollable_frame
        }

    main_notebook.bind("<<NotebookTabChanged>>", lambda event: on_tab_change(event, tab_frames, db))

    window.report_callback_exception = error_message
    window.protocol("WM_DELETE_WINDOW", lambda: close_app(db, window))
    window.mainloop()

if __name__ == "__main__":
    main()