"""Entry point. Builds the main window, notebook tabs and scrollable pages, then starts the app."""
import tkinter as tk
from config import *
from tkinter import Event, messagebox, ttk
from types import TracebackType
from database import RestaurantDatabase
from ui_helpers import add_button_hover
from tabs import show_menu, show_customers, show_orders, show_completed
from order_form import open_new_order_form

def error_message(error_type: type[BaseException], message: BaseException, error_trace: TracebackType) -> None:
    """Shows any unexpected error in a pop-up instead of crashing silently."""
    messagebox.showerror("Something went wrong", f"{message}, {error_type}")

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