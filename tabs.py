import tkinter as tk
from tkinter import ttk


class Tab:

    tabs = ttk.Notebook(window)
    tabs.pack(fill="both", expand=True)

    menu_tab = tk.Frame(tabs)

    customers_tab = tk.Frame(tabs)

    orders_tab = tk.Frame(tabs)

    completed_tab = tk.Frame(tabs)

    tabs.add(menu_tab, text="MENU")
    tabs.add(customers_tab, text="CUSTOMERS")
    tabs.add(orders_tab, text="ORDERS")
    tabs.add(completed_tab, text="COMPLETED ORDERS")