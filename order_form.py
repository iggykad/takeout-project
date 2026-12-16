import tkinter as tk
from tkinter import ttk, messagebox
from RestaurantDatabase import RestaurantDatabase, find_customer, get_menu_items, insert_customer, insert_order, item_save
from config import *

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

def create_order(delivery_choice: tk.BooleanVar, form: tk.Toplevel, dish_picker: ttk.Combobox, quantity_box: tk.Spinbox, menu: list[tuple], found_customer: dict, name_box: tk.Entry, phone_box: tk.Entry, refresh_orders, db: RestaurantDatabase) -> None:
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

        refresh_orders()
        form.destroy()

        messagebox.showinfo("Order created", f"Order #{new_id:04d} created")



class OrderForm():

    def __init__ (self, orders_scrollable_frame: tk.Frame, db: RestaurantDatabase, refresh_orders) -> None:
        """Opens a separate window to create a new order"""

        found_customer: dict[str, int] = {}
        
        form = tk.Toplevel(orders_scrollable_frame)
        form.title("New order")
        form.config(bg=BG_COLOUR)
        form.geometry(FORM_SIZE)
        tk.Label(form, text="NEW ORDER", bg=BG_COLOUR, fg=TEXT_COLOUR, font=FONT_HEADING).pack(pady=FORM_HEADING_PADDING)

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
            command=lambda: create_order(delivery_choice, form, dish_picker, quantity_box, menu, found_customer, name_box, phone_box, refresh_orders, db),
            bg=HOVER_COLOUR, fg=TEXT_COLOUR, font=FONT_BODY, relief="flat",
            cursor="hand2", activebackground=HOVER_COLOUR)
        
        create_button.pack(pady=FORM_BUTTON_PADDING, anchor="w")
        add_button_hover(create_button)

    