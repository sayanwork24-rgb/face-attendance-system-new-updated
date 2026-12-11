
import threading

from flask import Blueprint, jsonify, Response

from app.auth import login_required
from recognition.camera_worker import CameraWorker


camera_bp = Blueprint("camera", __name__)

camera_worker = None
worker_lock = threading.RLock()


# =====================================
# START CAMERA
# =====================================

@camera_bp.route("/camera/start", methods=["POST"])
@login_required
def start_camera():

    global camera_worker

    with worker_lock:

        try:

            if camera_worker is None:

                camera_worker = CameraWorker()

            if not camera_worker.running:

                camera_worker.start()

            return jsonify({
                "success": True,
                "message": "Camera started successfully."
            })

        except Exception as error:

            failed_worker = camera_worker

            # Try to clean up a failed startup
            if failed_worker is not None:

                try:
                    failed_worker.stop()
                except Exception:
                    pass

                if not failed_worker.running:
                    camera_worker = None

            return jsonify({
                "success": False,
                "message": str(error)
            }), 500


# =====================================
# STOP CAMERA
# =====================================

@camera_bp.route("/camera/stop", methods=["POST"])
@login_required
def stop_camera():

    global camera_worker

    with worker_lock:

        if camera_worker is None:

            return jsonify({
                "success": True,
                "message": "Camera is already stopped."
            })

        try:

            camera_worker.stop()

            if not camera_worker.running:
                camera_worker = None

            return jsonify({
                "success": True,
                "message": "Camera stopped successfully."
            })

        except Exception as error:

            return jsonify({
                "success": False,
                "message": str(error)
            }), 500


# =====================================
# CAMERA STATUS
# =====================================

@camera_bp.route("/camera/status")
@login_required
def camera_status():

    with worker_lock:

        worker = camera_worker

    if worker is None or not worker.running:

        return jsonify({
            "status": "stopped",
            "message": "Camera is not running."
        })

    return jsonify(worker.get_status())


# =====================================
# LIVE VIDEO FEED
# =====================================

@camera_bp.route("/camera/video_feed")
@login_required
def video_feed():

    with worker_lock:

        worker = camera_worker

        if worker is None or not worker.running:

            return jsonify({
                "success": False,
                "message": "Camera is not running."
            }), 503

    response = Response(
        worker.generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

    # Prevent browser and proxy caching
    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, max-age=0"
    )

    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    response.headers["X-Accel-Buffering"] = "no"

    return response
