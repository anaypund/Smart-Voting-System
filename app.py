from flask import Flask, render_template, Response, session
import cv2
import os
from dotenv import load_dotenv
from routes.auth import auth_bp
from routes.vote import vote_bp
from routes.admin import admin_bp

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

app.register_blueprint(auth_bp)
app.register_blueprint(vote_bp)
app.register_blueprint(admin_bp)

camera = None

def get_camera():
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera

def generate_frames():
    while True:
        cam = get_camera()
        success, frame = cam.read()
        if not success:
            break
        else:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/release_camera', methods=['POST'])
def release_camera():
    global camera
    if camera is not None:
        camera.release()
        camera = None
    return {'success': True}

@app.teardown_appcontext
def cleanup(exception=None):
    global camera
    if camera is not None:
        camera.release()
        camera = None

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
