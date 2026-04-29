import logging
import config

def setup_logger():
    logger = logging.getLogger("StoreLogger")
    logger.setLevel(logging.INFO)
    
    # Create file handler
    fh = logging.FileHandler(config.LOG_FILE_PATH)
    fh.setLevel(logging.INFO)
    
    # Create console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    # Create formatter and add it to the handlers
    formatter = logging.Formatter('%(asctime)s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    # Add the handlers to the logger
    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)
        
    return logger

store_logger = setup_logger()

def log_transaction(user_id, action, cost, balance, details=""):
    """
    Format: [TIMESTAMP] USER_ID | ITEM_ADDED/CHECKOUT | COST | BALANCE | DETAILS
    """
    msg = f"USER:{user_id} | {action} | COST:${cost:.2f} | BAL:${balance:.2f} | {details}"
    store_logger.info(msg)
