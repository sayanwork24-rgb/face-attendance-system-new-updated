
import cv2
import threading
import time

from recognition.camera import open_camera, release_camera
from services.attendance_pipeline import AttendancePipeline


class CameraWorker:

    # Preview encoding target
    PREVIEW_FPS = 20

    # Recognition target
    PROCESSING_FPS = 5

    JPEG_QUALITY = 75

    def __init__(self, camera_index=0):

        self.camera_index = camera_index

        self.camera = None
        self.pipeline = None

        self.capture_thread = None
        self.processing_thread = None

        self.running = False

        self.stop_event = threading.Event()
        self.frame_ready_event = threading.Event()
        self.new_frame_event = threading.Event()

        self.frame_lock = threading.Lock()
        self.result_lock = threading.Lock()
        self.lifecycle_lock = threading.Lock()

        self.latest_frame = None
        self.latest_jpeg = None
        self.latest_jpeg_seq = 0
        self.frame_seq = 0

        self.latest_result = {
            "status": "stopped",
            "message": "Camera is not running."
        }

        self.overlay = {
            "face_locations": [],
            "display_text": ""
        }

    # =====================================
    # START CAMERA
    # =====================================

    def start(self):

        with self.lifecycle_lock:

            if self.running:
                return

            self.pipeline = AttendancePipeline()

            try:

                self.camera = open_camera(self.camera_index)

            except Exception:

                self.pipeline = None
                raise

            self.stop_event.clear()
            self.frame_ready_event.clear()
            self.new_frame_event.clear()

            with self.frame_lock:

                self.latest_frame = None
                self.latest_jpeg = None
                self.latest_jpeg_seq = 0
                self.frame_seq = 0

            self.running = True

            self.capture_thread = threading.Thread(
                target=self._capture_loop,
                name="CameraCapture",
                daemon=True
            )

            self.processing_thread = threading.Thread(
                target=self._processing_loop,
                name="FaceProcessing",
                daemon=True
            )

            self.capture_thread.start()
            self.processing_thread.start()

            # Wait for the first encoded webcam frame

            if not self.frame_ready_event.wait(timeout=5):

                self.stop_event.set()
                self.new_frame_event.set()

                if self.capture_thread:
                    self.capture_thread.join(timeout=3)

                if self.processing_thread:
                    self.processing_thread.join(timeout=3)

                if (
                    self.capture_thread
                    and self.capture_thread.is_alive()
                ) or (
                    self.processing_thread
                    and self.processing_thread.is_alive()
                ):

                    raise RuntimeError(
                        "Camera is still initializing. Please wait."
                    )

                self.capture_thread = None
                self.processing_thread = None
                self.pipeline = None
                self.running = False

                raise RuntimeError(
                    "Webcam is not responding. Please check camera access."
                )

    # =====================================
    # CAMERA CAPTURE + PREVIEW ENCODING
    # =====================================

    def _capture_loop(self):

        encode_interval = 1.0 / self.PREVIEW_FPS
        last_encode_time = 0.0

        try:

            while not self.stop_event.is_set():

                success, frame = self.camera.read()

                if not success:

                    time.sleep(0.01)
                    continue

                current_time = time.monotonic()

                # Publish the newest frame for recognition

                with self.frame_lock:

                    self.latest_frame = frame.copy()
                    self.frame_seq += 1

                    self.new_frame_event.set()

                # Limit JPEG encoding to the preview target FPS

                if (
                    current_time - last_encode_time
                    < encode_interval
                    and self.latest_jpeg is not None
                ):

                    continue

                last_encode_time = current_time

                # Get the latest recognition overlay

                with self.result_lock:

                    locations = self.overlay[
                        "face_locations"
                    ].copy()

                    label = self.overlay["display_text"]

                display_frame = frame.copy()

                for top, right, bottom, left in locations:

                    cv2.rectangle(
                        display_frame,
                        (left, top),
                        (right, bottom),
                        (0, 255, 0),
                        2
                    )

                    if label:

                        cv2.putText(
                            display_frame,
                            label,
                            (left, max(top - 10, 25)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 255, 0),
                            2
                        )

                # Encode JPEG

                success, buffer = cv2.imencode(
                    ".jpg",
                    display_frame,
                    [
                        cv2.IMWRITE_JPEG_QUALITY,
                        self.JPEG_QUALITY
                    ]
                )

                if success:

                    with self.frame_lock:

                        self.latest_jpeg = buffer.tobytes()
                        self.latest_jpeg_seq += 1

                    self.frame_ready_event.set()

        except Exception as error:

            with self.result_lock:

                self.latest_result = {
                    "status": "error",
                    "message": str(error)
                }

        finally:

            if self.camera is not None:

                release_camera(self.camera)
                self.camera = None

            self.running = False
            self.stop_event.set()
            self.new_frame_event.set()

    # =====================================
    # FACE RECOGNITION PROCESSING
    # =====================================

    def _processing_loop(self):

        process_interval = 1.0 / self.PROCESSING_FPS
        last_process_time = 0.0

        while not self.stop_event.is_set():

            # Wait for a genuinely new camera frame

            if not self.new_frame_event.wait(timeout=0.5):
                continue

            if self.stop_event.is_set():
                break

            # Limit recognition frequency

            remaining = (
                process_interval
                - (time.monotonic() - last_process_time)
            )

            if remaining > 0:
                self.stop_event.wait(remaining)

            if self.stop_event.is_set():
                break

            # Take the newest available frame.
            # Clear the event while holding the same lock used by capture.

            with self.frame_lock:

                frame = (
                    self.latest_frame.copy()
                    if self.latest_frame is not None
                    else None
                )

                self.new_frame_event.clear()

            if frame is None:
                continue

            start_time = time.perf_counter()

            try:

                result = self.pipeline.process_frame(frame)

                processing_time = (
                    time.perf_counter() - start_time
                ) * 1000

                result["processing_ms"] = round(
                    processing_time,
                    2
                )

                with self.result_lock:

                    self.latest_result = result

                    self.overlay = {

                        "face_locations": result.get(
                            "face_locations",
                            []
                        ),

                        "display_text": result.get(
                            "display_text",
                            result.get("message", "")
                        )
                    }

            except Exception as error:

                with self.result_lock:

                    self.latest_result = {
                        "status": "error",
                        "message": str(error)
                    }

            last_process_time = time.monotonic()

    # =====================================
    # CAMERA STATUS
    # =====================================

    def get_status(self):

        with self.result_lock:

            return self.latest_result.copy()

    # =====================================
    # MJPEG VIDEO STREAM
    # =====================================

    def generate_frames(self):

        last_sequence = -1

        while self.running and not self.stop_event.is_set():

            with self.frame_lock:

                frame = self.latest_jpeg
                sequence = self.latest_jpeg_seq

            # Send only a new JPEG frame

            if frame is not None and sequence != last_sequence:

                last_sequence = sequence

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n"
                    b"Content-Length: "
                    + str(len(frame)).encode()
                    + b"\r\n\r\n"
                    + frame
                    + b"\r\n"
                )

            else:

                time.sleep(0.005)

    # =====================================
    # STOP CAMERA
    # =====================================

    def stop(self):

        with self.lifecycle_lock:

            # Also clean up if capture thread already stopped

            self.stop_event.set()
            self.new_frame_event.set()

            if self.capture_thread:

                self.capture_thread.join(timeout=3)

            if self.processing_thread:

                self.processing_thread.join(timeout=3)

            threads_alive = (

                (
                    self.capture_thread
                    and self.capture_thread.is_alive()
                )

                or

                (
                    self.processing_thread
                    and self.processing_thread.is_alive()
                )
            )

            if threads_alive:

                raise RuntimeError(
                    "Camera is still stopping. Please wait before restarting."
                )

            # Release camera if capture thread did not release it

            if self.camera is not None:

                release_camera(self.camera)
                self.camera = None

            self.capture_thread = None
            self.processing_thread = None

            self.pipeline = None

            with self.frame_lock:

                self.latest_frame = None
                self.latest_jpeg = None
                self.latest_jpeg_seq = 0
                self.frame_seq = 0

            with self.result_lock:

                self.latest_result = {
                    "status": "stopped",
                    "message": "Camera is not running."
                }

                self.overlay = {
                    "face_locations": [],
                    "display_text": ""
                }

            self.frame_ready_event.clear()
            self.new_frame_event.clear()

            self.running = False
