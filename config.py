import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'yolov8n.pt') # Using YOLOv8 nano for speed on Jetson
USERS_DB_PATH = os.path.join(BASE_DIR, 'users.json')
LOG_FILE_PATH = os.path.join(BASE_DIR, 'transactions.log')

# Simulation settings
INPUT_MODE = 'LIVE' # 'LIVE' or 'SIMULATION'
SIMULATION_VIDEO_PATH = None
SIMULATION_DIR = os.path.join(BASE_DIR, 'simulations')
if not os.path.exists(SIMULATION_DIR):
    os.makedirs(SIMULATION_DIR)

# Camera Setup
CAMERA_INDEX = 0 # 0 for default laptop webcam, adjust for USB camera
FRAME_WIDTH = 1920
FRAME_HEIGHT = 1080

# Zones (Example Coordinates, x1, y1, x2, y2)
# These represent regions in the camera frame
ENTRY_ZONE = (0, 0, 300, 1080)       # Left side of frame
EXIT_ZONE = (1620, 0, 1920, 1080)    # Right side of frame
SHELF_ZONE = (400, 200, 1500, 800)   # Center region

# Prices mapping (class_name: price)
PRODUCT_PRICES = {
    'apple': 1.50,
    'orange': 2.00,
    'bottle': 3.50,
    'cup': 5.00,
    'cell phone': 10.00
}

# Display Settings
FONT = 0 # cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.8
FONT_THICKNESS = 2
COLOR_TEXT = (255, 255, 255)
COLOR_ENTRY = (0, 255, 0)
COLOR_EXIT = (0, 0, 255)
COLOR_SHELF = (255, 255, 0)
