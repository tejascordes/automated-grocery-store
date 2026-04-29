import utils
import config
import time

def process_zones(current_people, active_users, available_users, events):
    """
    Checks people against ENTRY and EXIT zones to handle store entry and checkout.
    """
    for track_id, box in current_people.items():
        # Virtual Gate (Entry)
        if track_id not in active_users:
            if utils.is_box_in_zone(box, config.ENTRY_ZONE):
                for uid, user in available_users.items():
                    if uid not in active_users.values():
                        if user.balance <= 0:
                            if user.is_authorized:
                                user.is_authorized = False
                                events.append({
                                    "type": "ENTRY_DENIED",
                                    "user": uid,
                                    "product": None,
                                    "cost": 0,
                                    "balance": user.balance,
                                    "timestamp": time.time(),
                                    "details": "Entry Denied: Insufficient balance"
                                })
                                utils.save_users(available_users)
                        else:
                            if user.is_authorized:
                                events.append({
                                    "type": "ENTER",
                                    "user": uid,
                                    "product": None,
                                    "cost": 0,
                                    "balance": user.balance,
                                    "timestamp": time.time(),
                                    "details": "Entered store"
                                })
                        # Track the user regardless so we don't process entry again next frame
                        active_users[track_id] = uid
                        break
                        
        # Exit Zone (Checkout)
        elif track_id in active_users:
            if utils.is_box_in_zone(box, config.EXIT_ZONE):
                uid = active_users[track_id]
                user = available_users[uid]
                success, cost = user.checkout()
                if success:
                    events.append({
                        "type": "CHECKOUT",
                        "user": uid,
                        "product": None,
                        "cost": cost,
                        "balance": user.balance,
                        "timestamp": time.time(),
                        "details": "Successful checkout"
                    })
                else:
                    events.append({
                        "type": "CHECKOUT_FAILED",
                        "user": uid,
                        "product": None,
                        "cost": cost,
                        "balance": user.balance,
                        "timestamp": time.time(),
                        "details": "Insufficient balance"
                    })
                utils.save_users(available_users)
                del active_users[track_id]
