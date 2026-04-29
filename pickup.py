import math
import utils
import config
import time

MISSING_THRESHOLD = 30
DISTANCE_THRESHOLD = 150.0

def get_distance(box1, box2):
    """Calculate Euclidean distance between the centers of two bounding boxes."""
    cx1, cy1 = (box1[0] + box1[2]) / 2, (box1[1] + box1[3]) / 2
    cx2, cy2 = (box2[0] + box2[2]) / 2, (box2[1] + box2[3]) / 2
    return math.sqrt((cx1 - cx2)**2 + (cy1 - cy2)**2)

def process_pickups(tracked_products, current_products, current_people, missing_counter, active_users, available_users, events, frame_index):
    """
    Handles tracking missing products and detecting pickups using IoU and Distance thresholds.
    Returns the updated tracked_products dictionary.
    """
    # 1. Update missing counters
    for prod_id in list(tracked_products.keys()):
        if prod_id not in current_products:
            missing_counter[prod_id] = missing_counter.get(prod_id, 0) + 1
        else:
            missing_counter[prod_id] = 0
            
    # 2. Check for pickups
    products_to_remove = []
    
    for prod_id, missing_count in missing_counter.items():
        if missing_count >= MISSING_THRESHOLD and prod_id in tracked_products:
            prod_data = tracked_products[prod_id]
            prod_box = prod_data["box"]
            prod_name = prod_data["name"]
            last_seen = prod_data["last_seen"]
            near_history = prod_data.get("near_history_dict", {})
            
            # Shelf Validation
            if not utils.is_box_in_zone(prod_box, config.SHELF_ZONE):
                # Product disappeared outside the shelf zone; not a valid pick
                products_to_remove.append(prod_id)
                continue
            
            picked = False
            # Find a person who was near it within 5 frames of its disappearance
            for person_id, last_near_frame in near_history.items():
                if last_seen - last_near_frame <= 5:
                    if person_id in active_users:
                        uid = active_users[person_id]
                        user = available_users[uid]
                        price = config.PRODUCT_PRICES.get(prod_name, 0)
                        user.add_to_cart(prod_name, price)
                        
                        events.append({
                            "type": "PICK",
                            "user": uid,
                            "product": prod_name,
                            "cost": price,
                            "balance": user.balance,
                            "timestamp": time.time(),
                            "details": f"Temporary Charge: Picked {prod_name}"
                        })
                        
                        utils.save_users(available_users)
                        picked = True
                        break
                        
            if picked or missing_count > MISSING_THRESHOLD * 5:
                # Remove if picked, or if it's been missing for way too long (give up)
                products_to_remove.append(prod_id)

    # Clean up missing counter and tracked products
    for prod_id in products_to_remove:
        if prod_id in tracked_products:
            del tracked_products[prod_id]
        if prod_id in missing_counter:
            del missing_counter[prod_id]
            
    # 3. Update tracked_products with current frame data
    for prod_id, (box, class_name) in current_products.items():
        near_history_dict = tracked_products.get(prod_id, {}).get("near_history_dict", {})
        
        # Calculate distance to current people
        for person_id, person_box in current_people.items():
            if get_distance(box, person_box) < DISTANCE_THRESHOLD or utils.get_iou(box, person_box) > 0.1:
                near_history_dict[person_id] = frame_index
                
        tracked_products[prod_id] = {
            "box": box,
            "name": class_name,
            "last_seen": frame_index,
            "near_history_dict": near_history_dict
        }
        
    return tracked_products, missing_counter
