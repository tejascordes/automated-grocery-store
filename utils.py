import json
import os
import config

class User:
    def __init__(self, user_id, name, balance, cart_items, is_authorized):
        self.user_id = user_id
        self.name = name
        self.balance = balance
        self.cart_items = cart_items
        self.is_authorized = is_authorized

    def add_to_cart(self, item_name, price):
        self.cart_items.append(item_name)
        
    def checkout(self):
        total_cost = sum(config.PRODUCT_PRICES.get(item, 0) for item in self.cart_items)
        if self.balance >= total_cost:
            self.balance -= total_cost
            self.cart_items = []
            return True, total_cost
        return False, total_cost

    def to_dict(self):
        return {
            "name": self.name,
            "balance": self.balance,
            "cart_items": self.cart_items,
            "is_authorized": self.is_authorized
        }

def load_users():
    if not os.path.exists(config.USERS_DB_PATH):
        return {}
    with open(config.USERS_DB_PATH, 'r') as f:
        data = json.load(f)
    users = {}
    for uid, udata in data.items():
        users[str(uid)] = User(
            str(uid), 
            udata.get('name', f"User {uid}"),
            udata.get('balance', 0.0),
            udata.get('cart_items', []),
            udata.get('is_authorized', False)
        )
    return users

def save_users(users_dict):
    data = {uid: user.to_dict() for uid, user in users_dict.items()}
    with open(config.USERS_DB_PATH, 'w') as f:
        json.dump(data, f, indent=2)

def reset_users():
    default_state = {
        "1": {"name": "Alice", "balance": 150.0, "cart_items": [], "is_authorized": True},
        "2": {"name": "Bob", "balance": 50.0, "cart_items": [], "is_authorized": True},
        "3": {"name": "Charlie", "balance": 0.0, "cart_items": [], "is_authorized": False}
    }
    with open(config.USERS_DB_PATH, 'w') as f:
        json.dump(default_state, f, indent=2)

def is_box_in_zone(box, zone):
    """
    Checks if the center of the box is within the given zone.
    box: (x1, y1, x2, y2)
    zone: (zx1, zy1, zx2, zy2)
    """
    bx1, by1, bx2, by2 = box
    cx = (bx1 + bx2) / 2
    cy = (by1 + by2) / 2
    
    zx1, zy1, zx2, zy2 = zone
    return zx1 <= cx <= zx2 and zy1 <= cy <= zy2

def get_iou(bb1, bb2):
    """
    Calculate the Intersection over Union (IoU) of two bounding boxes.
    """
    # Fix out of bounds cases
    if bb1[0] >= bb1[2] or bb1[1] >= bb1[3] or bb2[0] >= bb2[2] or bb2[1] >= bb2[3]:
        return 0.0

    x_left = max(bb1[0], bb2[0])
    y_top = max(bb1[1], bb2[1])
    x_right = min(bb1[2], bb2[2])
    y_bottom = min(bb1[3], bb2[3])

    if x_right < x_left or y_bottom < y_top:
        return 0.0

    intersection_area = (x_right - x_left) * (y_bottom - y_top)
    bb1_area = (bb1[2] - bb1[0]) * (bb1[3] - bb1[1])
    bb2_area = (bb2[2] - bb2[0]) * (bb2[3] - bb2[1])
    iou = intersection_area / float(bb1_area + bb2_area - intersection_area)
    return iou
