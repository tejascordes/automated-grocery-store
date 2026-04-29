import cv2
import config

def preprocess_frame(frame):
    """
    Resize the frame if it doesn't match the configured dimensions.
    Returns the preprocessed frame.
    """
    h, w = frame.shape[:2]
    if w != config.FRAME_WIDTH or h != config.FRAME_HEIGHT:
        frame = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
    return frame

def draw_zones(frame):
    """
    Draw entry, exit, and shelf zones on the frame for visual debugging.
    """
    # Entry
    cv2.rectangle(frame, (config.ENTRY_ZONE[0], config.ENTRY_ZONE[1]), 
                  (config.ENTRY_ZONE[2], config.ENTRY_ZONE[3]), config.COLOR_ENTRY, 2)
    cv2.putText(frame, "ENTRY", (config.ENTRY_ZONE[0] + 10, config.ENTRY_ZONE[1] + 30), 
                config.FONT, config.FONT_SCALE, config.COLOR_ENTRY, config.FONT_THICKNESS)
    
    # Exit
    cv2.rectangle(frame, (config.EXIT_ZONE[0], config.EXIT_ZONE[1]), 
                  (config.EXIT_ZONE[2], config.EXIT_ZONE[3]), config.COLOR_EXIT, 2)
    cv2.putText(frame, "EXIT", (config.EXIT_ZONE[0] + 10, config.EXIT_ZONE[1] + 30), 
                config.FONT, config.FONT_SCALE, config.COLOR_EXIT, config.FONT_THICKNESS)
    
    # Shelf
    cv2.rectangle(frame, (config.SHELF_ZONE[0], config.SHELF_ZONE[1]), 
                  (config.SHELF_ZONE[2], config.SHELF_ZONE[3]), config.COLOR_SHELF, 2)
    cv2.putText(frame, "SHELF", (config.SHELF_ZONE[0] + 10, config.SHELF_ZONE[1] + 30), 
                config.FONT, config.FONT_SCALE, config.COLOR_SHELF, config.FONT_THICKNESS)
    return frame
