"""Small reusable UI effects: row hover colours, details panel animation, button hover."""
import tkinter as tk
from config import *

def set_row_colour(frame: tk.Frame, colour: str) -> None: 
    """changes background colour of a row"""

    frame.config(bg=colour)
    for child in frame.winfo_children():
        if isinstance(child, tk.Label): # checks whether the child is a tk.Label, e.g ttk widgets don't have a bg option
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