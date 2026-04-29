import config

def parse_yolo_results(results, conf_threshold=0.4):
    """
    Parses YOLO tracking results, applies confidence filtering,
    and returns dictionaries of people and products.
    """
    current_people = {}
    current_products = {}
    
    if not results or not results[0].boxes:
        return current_people, current_products
        
    boxes = results[0].boxes.xyxy.cpu().numpy()
    confs = results[0].boxes.conf.cpu().numpy()
    track_ids = results[0].boxes.id.cpu().numpy() if results[0].boxes.id is not None else []
    class_ids = results[0].boxes.cls.cpu().numpy()
    names = results[0].names
    
    for box, conf, track_id, cls_id in zip(boxes, confs, track_ids, class_ids):
        # Apply Confidence Filtering
        if conf < conf_threshold:
            continue
            
        class_name = names[int(cls_id)]
        track_id_int = int(track_id)
        
        if class_name == 'person':
            current_people[track_id_int] = box
        elif class_name in config.PRODUCT_PRICES:
            current_products[track_id_int] = (box, class_name)
            
    return current_people, current_products
