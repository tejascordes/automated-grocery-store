import cv2
import time
import threading
from inference import StoreModel
import preprocessing
import utils
import logger
import config
import tracking
import zones
import pickup
import atexit
import csv

# Global state for Flask to consume
latest_frame = None
active_users = {}  # {track_id: user_id}
available_users = utils.load_users()
events_queue = []  # Optional Event Queue

FRAME_SKIP = 2

performance_stats = {"fps": [], "inference_time": []}

def save_performance_stats():
    if performance_stats["fps"] and performance_stats["inference_time"]:
        avg_fps = sum(performance_stats["fps"]) / len(performance_stats["fps"])
        avg_inf = sum(performance_stats["inference_time"]) / len(performance_stats["inference_time"])
        with open("performance_stats.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Metric", "Average Value"])
            writer.writerow(["FPS", f"{avg_fps:.2f}"])
            writer.writerow(["Inference Time (ms)", f"{avg_inf:.2f}"])
        print("Performance stats saved to performance_stats.csv")

atexit.register(save_performance_stats)

def run_camera_loop():
    global latest_frame, active_users, available_users, events_queue
    current_mode = config.INPUT_MODE
    current_video_path = config.SIMULATION_VIDEO_PATH
    
    if current_mode == 'SIMULATION' and current_video_path:
        cap = cv2.VideoCapture(current_video_path)
    else:
        cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW) if isinstance(config.CAMERA_INDEX, int) and __import__("os").name == "nt" else cv2.VideoCapture(config.CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    
    model = StoreModel()
    
    tracked_products = {} # {prod_id: {"box": box, "name": name, "last_seen": frame_idx}}
    missing_counter = {}  # {prod_id: count}
    
    prev_time = time.time()
    fps_ema = 0.0
    frame_index = 0
    last_results = None
    
    last_people_boxes = {}
    lost_people = {} # {track_id: {"user_id": uid, "box": box, "frame": frame_index}}
    
    while True:
        if current_mode != config.INPUT_MODE or (config.INPUT_MODE == 'SIMULATION' and current_video_path != config.SIMULATION_VIDEO_PATH):
            current_mode = config.INPUT_MODE
            current_video_path = config.SIMULATION_VIDEO_PATH
            
            cap.release()
            if current_mode == 'SIMULATION' and current_video_path:
                cap = cv2.VideoCapture(current_video_path)
            else:
                cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW) if isinstance(config.CAMERA_INDEX, int) and __import__("os").name == "nt" else cv2.VideoCapture(config.CAMERA_INDEX)
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
                
        ret, frame = cap.read()
        if not ret:
            if current_mode == 'SIMULATION':
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            else:
                time.sleep(0.1)
                continue
            
        frame_index += 1
        frame = preprocessing.preprocess_frame(frame)
        frame = preprocessing.draw_zones(frame)
        
        # Tracking with Frame Skipping
        if frame_index % FRAME_SKIP == 0 or last_results is None:
            results = model.track(frame)
            last_results = results
        else:
            results = last_results
            
        current_time = time.time()
        current_fps = 1 / max((current_time - prev_time), 0.001)
        prev_time = current_time
        
        # EMA FPS Calculation
        if fps_ema == 0.0:
            fps_ema = current_fps
        else:
            fps_ema = 0.9 * fps_ema + 0.1 * current_fps
        
        # Inference Time estimation
        if results and hasattr(results[0], 'speed'):
            inf_time = results[0].speed.get('inference', 0.0)
            performance_stats["inference_time"].append(inf_time)
            performance_stats["fps"].append(fps_ema)
            cv2.putText(frame, f"FPS: {fps_ema:.1f} | Inf Time: {inf_time:.1f}ms", (10, 30), config.FONT, 0.8, config.COLOR_TEXT, 2)
        else:
            cv2.putText(frame, f"FPS: {fps_ema:.1f}", (10, 30), config.FONT, 0.8, config.COLOR_TEXT, 2)
            
        if current_mode == 'SIMULATION':
            cv2.putText(frame, "SIMULATION MODE", (config.FRAME_WIDTH // 2 - 150, 50), config.FONT, 1.2, (0, 0, 255), 3)
        
        if results:
            current_people, current_products = tracking.parse_yolo_results(results, conf_threshold=0.4)
            
            # --- Robust Tracking (Memory Logic) ---
            # Cleanup old lost people (> 30 frames)
            for old_tid in list(lost_people.keys()):
                if frame_index - lost_people[old_tid]["frame"] > 30:
                    del lost_people[old_tid]

            # Detect recently lost
            for track_id, uid in list(active_users.items()):
                if track_id not in current_people and track_id in last_people_boxes:
                    lost_people[track_id] = {
                        "user_id": uid,
                        "box": last_people_boxes[track_id],
                        "frame": frame_index
                    }
                    del active_users[track_id]
            
            # Re-assignment for flickers
            for track_id, box in current_people.items():
                if track_id not in active_users:
                    for lost_tid, lost_data in list(lost_people.items()):
                        dist = pickup.get_distance(box, lost_data["box"])
                        if dist <= 50.0:
                            active_users[track_id] = lost_data["user_id"]
                            del lost_people[lost_tid]
                            break
            # ----------------------------------------
            
            # Draw bounding boxes and evaluate entry/exit
            for track_id, box in current_people.items():
                x1, y1, x2, y2 = map(int, box)
                color = (255, 0, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                user_str = f"Person {track_id}"
                if track_id in active_users:
                    uid = active_users[track_id]
                    uname = available_users[uid].name
                    user_str = f"{uname} (ID:{uid})"
                    
                cv2.putText(frame, user_str, (x1, y1 - 10), config.FONT, 0.5, color, 2)
                
            for track_id, (box, class_name) in current_products.items():
                x1, y1, x2, y2 = map(int, box)
                color = (0, 255, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, f"{class_name} ID:{track_id}", (x1, y1 - 10), config.FONT, 0.5, color, 1)

            # Process Zones (Entry/Exit)
            zones.process_zones(current_people, active_users, available_users, events_queue)
            
            # Process Pickups (Disappearances)
            tracked_products, missing_counter = pickup.process_pickups(
                tracked_products, current_products, current_people, 
                missing_counter, active_users, available_users, 
                events_queue, frame_index
            )
            
            last_people_boxes = {tid: box for tid, box in current_people.items()}
            
        # Process events queue and write to logger
        while events_queue:
            event = events_queue.pop(0)
            logger.log_transaction(event["user"], event["type"], event["cost"], event["balance"], event["details"])
            
        ret, buffer = cv2.imencode('.jpg', frame)
        if ret:
            latest_frame = buffer.tobytes()

def start_camera_thread():
    t = threading.Thread(target=run_camera_loop, daemon=True)
    t.start()
