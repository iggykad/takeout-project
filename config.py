from dotenv import load_dotenv
import os 

load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))

#global constants 

"""starting dimensions in pixels"""
STARTING_SIZE = "1920x1080"
MIN_WIDTH = 1920
MAX_WIDTH = 1920
MIN_HEIGHT = 1080
MAX_HEIGHT = 1080


#TODO label variables
BG_COLOUR = "#1E1E1E" 
ROW_COLOUR = "#2D2D2D"
HOVER_COLOUR = "#3A3A3A"
TEXT_COLOUR = "#D8D8C0" 
ACCENT_COLOUR = "#C8A24A"
FONT_BODY = ("Roboto", 12)
FONT_HEADING = ("Consolas", 20, "bold")
COLUMN_WIDTHS = [8, 22, 14, 12, 18, 10]
COLUMN_PADDING = 10
SCROLLBAR_WIDTH_PX = 20
TAB_PADDING = [10, 5]
ORDER_PADDING_X = 10
ORDER_PADDING_Y = 10
ANIMATION_STEP = 30
ROW_HEIGHT_OPEN = 90 #frame speed for order rows