import tkinter as tk
from config import *
from tkinter import Event, messagebox, ttk
from types import TracebackType
from database import RestaurantDatabase, get_menu_items, find_customer, insert_order, insert_customer, item_save
from ui_helpers import add_button_hover
from tabs import show_menu, show_customers, show_orders, show_completed

def error_message(error_type: type[BaseException], message: BaseException, error_trace: TracebackType) -> None:
    messagebox.showerror("Something went wrong", f"{message}, {error_type}")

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