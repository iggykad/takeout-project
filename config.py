"""All constants for the app (colours, fonts, sizes, spacing) and database settings loaded from .env."""
from dotenv import load_dotenv
import os 

load_dotenv()

#DATABASE CREDENTIALS
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))


# global constants 

# STARTING DIMENSIONS IN PX
STARTING_SIZE = "1920x1080"
MIN_WIDTH = 1920
MAX_WIDTH = 1920
MIN_HEIGHT = 1080
MAX_HEIGHT = 1080
FORM_SIZE = "400x560"

# COLOURS
BG_COLOUR = "#1E1E1E" # background colour of pages and windows
ROW_COLOUR = "#2D2D2D" # order row colour, input box colour from new order form
HOVER_COLOUR = "#3A3A3A" # hover, button, details panel colour
TEXT_COLOUR = "#D8D8C0" # normal text
ACCENT_COLOUR = "#C8A24A" # column headers, form labels, certain hover colours

# FONTS
FONT_BODY = ("Roboto", 12)
FONT_HEADING = ("Consolas", 20, "bold")

# LAYOUT AND SPACING
COLUMN_WIDTHS = [8, 22, 14, 12, 18, 10] # order number, customer, date, type, status, total (in characters)
SCROLLBAR_WIDTH_PX = 20
ORDER_ROW_SPACING_X = 10
ORDER_ROW_SPACING_Y = 4

FORM_HEADING_PADDING = [15, 5]
FORM_LABEL_PADDING = [10, 0]
FORM_FIELD_PADDING = 5
FORM_BUTTON_PADDING = 10
COLUMN_PADDING = 10
TAB_PADDING = [10, 5] # horizontal and vertical padding inside each tab
ORDER_PADDING_X = 10
ORDER_PADDING_Y = 10
DETAILS_PADDING = 10
CELL_PADDING_X = 10
CELL_PADDING_Y = 8

# ANIMATION
ANIMATION_STEP = 30 
DETAILS_ANIMATION_DELAY = 10
DETAILS_PANEL_HEIGHT = 90

# FORM QUANTIY SPINBOX
MAX_QUANTITY = 10
QUANTITY_BOX_WIDTH = 5