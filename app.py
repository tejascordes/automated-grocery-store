import os
from flask import Flask, render_template, Response, jsonify, request
from werkzeug.utils import secure_filename
import main
import config
import utils

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

def gen_frames():
    while True:
        if main.latest_frame is not None:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + main.latest_frame + b'\r\n')
        else:
            # Send an empty frame or sleep to avoid maxing out CPU if no frame
            import time
            time.sleep(0.1)

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/store_status')
def store_status():
    users = main.available_users
    active_users_data = []
    
    for track_id, uid in list(main.active_users.items()):
        user = users.get(uid)
        if user:
            active_users_data.append({
                'track_id': track_id,
                'user_id': uid,
                'name': user.name,
                'balance': user.balance,
                'cart_items': user.cart_items,
                'cart_total': sum(config.PRODUCT_PRICES.get(item, 0) for item in user.cart_items)
            })
            
    return jsonify({'active_users': active_users_data})

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file part'}), 400
    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and (file.filename.endswith('.mp4') or file.filename.endswith('.avi')):
        filename = secure_filename(file.filename)
        filepath = os.path.join(config.SIMULATION_DIR, filename)
        file.save(filepath)
        config.SIMULATION_VIDEO_PATH = filepath
        config.INPUT_MODE = 'SIMULATION'
        return jsonify({'success': True, 'message': 'File uploaded successfully'})
    return jsonify({'error': 'Invalid file format. Only .mp4 and .avi allowed.'}), 400

@app.route('/toggle_mode', methods=['POST'])
def toggle_mode():
    data = request.json
    mode = data.get('mode')
    if mode in ['LIVE', 'SIMULATION']:
        if mode == 'SIMULATION' and not config.SIMULATION_VIDEO_PATH:
            return jsonify({'error': 'No simulation video uploaded yet'}), 400
        config.INPUT_MODE = mode
        return jsonify({'success': True, 'mode': config.INPUT_MODE})
    return jsonify({'error': 'Invalid mode'}), 400

@app.route('/reset', methods=['POST'])
def reset_simulation():
    main.active_users.clear()
    utils.reset_users()
    main.available_users = utils.load_users()
    return jsonify({'success': True})

if __name__ == '__main__':
    # Start the background thread for the camera loop
    main.start_camera_thread()
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
