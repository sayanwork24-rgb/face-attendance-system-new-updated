
import cv2
import threading
import time

from recognition.camera import open_camera, release_camera
from services.attendance_pipeline import AttendancePipeline


class CameraWorker:

    PREVIEW_FPS = 20
    PROCESSING_FPS = 5
    JPEG_QUALITY = 65
    PREVIEW_WIDTH = 640

    def __init__(self, camera_index=0):

        self.camera_index = camera_index

        self.camera = None
        self.pipeline = None

        self.capture_thread = None
        self.preview_thread = None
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
            "message": "Camera is not running.",
            "display_text": "Camera is currently stopped."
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

            self.stop_event.clear()
            self.frame_ready_event.clear()
            self.new_frame_event.clear()

            self.pipeline = AttendancePipeline()

            try:
                self.camera = open_camera(self.camera_index)

            except Exception:
                self.pipeline = None
                self.camera = None
                raise

            with self.frame_lock:

                self.latest_frame = None
                self.latest_jpeg = None
                self.latest_jpeg_seq = 0
                self.frame_seq = 0

            with self.result_lock:

                self.latest_result = {
                    "status": "running",
                    "message": "Camera is running.",
                    "display_text": "Waiting for student..."
                }

                self.overlay = {
                    "face_locations": [],
                    "display_text": ""
                }

            self.running = True

            self.capture_thread = threading.Thread(
                target=self._capture_loop,
                name="CameraCapture",
                daemon=True
            )

            self.preview_thread = threading.Thread(
                target=self._preview_loop,
                name="CameraPreview",
                daemon=True
            )

            self.processing_thread = threading.Thread(
                target=self._processing_loop,
                name="FaceProcessing",
                daemon=True
            )

            try:

                self.capture_thread.start()
                self.preview_thread.start()
                self.processing_thread.start()

            except Exception:

                self.stop_event.set()
                self.new_frame_event.set()

                self.running = False

                for thread in (
                    self.capture_thread,
                    self.preview_thread,
                    self.processing_thread
                ):
                    if thread and thread.is_alive():
                        thread.join(timeout=3)

                if self.camera is not None:
                    release_camera(self.camera)
                    self.camera = None

                self.pipeline = None

                raise

            if not self.frame_ready_event.wait(timeout=5):

                self.stop_event.set()
                self.new_frame_event.set()

                for thread in (
                    self.capture_thread,
                    self.preview_thread,
                    self.processing_thread
                ):
                    if thread and thread.is_alive():
                        thread.join(timeout=3)

                raise RuntimeError(
                    "Webcam is not responding. Please check camera access."
                )

    # =====================================
    # CAMERA CAPTURE THREAD
    # =====================================

    def _capture_loop(self):

        try:

            while not self.stop_event.is_set():

                success, frame = self.camera.read()

                if not success:
                    time.sleep(0.01)
                    continue

                with self.frame_lock:

                    self.latest_frame = frame
                    self.frame_seq += 1

                self.new_frame_event.set()

        except Exception as error:

            with self.result_lock:

                self.latest_result = {
                    "status": "error",
                    "message": str(error)
                }

            self.stop_event.set()

        finally:

            if self.camera is not None:
                release_camera(self.camera)
                self.camera = None

            self.running = False
            self.stop_event.set()
            self.new_frame_event.set()

    # =====================================
    # PREVIEW ENCODING THREAD
    # =====================================

    def _preview_loop(self):

        interval = 1.0 / self.PREVIEW_FPS
        last_sequence = -1

        try:

            while not self.stop_event.is_set():

                start_time = time.monotonic()

                with self.frame_lock:

                    if (
                        self.latest_frame is None
                        or self.frame_seq == last_sequence
                    ):
                        frame = None
                        sequence = last_sequence

                    else:
                        frame = self.latest_frame.copy()
                        sequence = self.frame_seq

                if frame is None:
                    self.stop_event.wait(0.005)
                    continue

                last_sequence = sequence

                with self.result_lock:

                    locations = self.overlay[
                        "face_locations"
                    ].copy()

                    label = self.overlay["display_text"]

                height, width = frame.shape[:2]

                scale = min(
                    1.0,
                    self.PREVIEW_WIDTH / width
                )

                if scale < 1.0:

                    frame = cv2.resize(
                        frame,
                        (
                            int(width * scale),
                            int(height * scale)
                        ),
                        interpolation=cv2.INTER_AREA
                    )

                for top, right, bottom, left in locations:

                    top = int(top * scale)
                    right = int(right * scale)
                    bottom = int(bottom * scale)
                    left = int(left * scale)

                    cv2.rectangle(
                        frame,
                        (left, top),
                        (right, bottom),
                        (0, 255, 0),
                        2
                    )

                    if label:

                        cv2.putText(
                            frame,
                            label,
                            (left, max(top - 10, 25)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            (0, 255, 0),
                            2
                        )

                success, buffer = cv2.imencode(
                    ".jpg",
                    frame,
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

                elapsed = time.monotonic() - start_time
                remaining = interval - elapsed

                if remaining > 0:
                    self.stop_event.wait(remaining)

        except Exception as error:

            with self.result_lock:

                self.latest_result = {
                    "status": "error",
                    "message": str(error)
                }

            self.stop_event.set()

    # =====================================
    # FACE RECOGNITION THREAD
    # =====================================

    def _processing_loop(self):

        interval = 1.0 / self.PROCESSING_FPS
        last_process_time = 0.0

        while not self.stop_event.is_set():

            if not self.new_frame_event.wait(timeout=0.5):
                continue

            if self.stop_event.is_set():
                break

            remaining = (
                interval -
                (time.monotonic() - last_process_time)
            )

            if remaining > 0:
                self.stop_event.wait(remaining)

            if self.stop_event.is_set():
                break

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

                result["processing_ms"] = round(
                    (time.perf_counter() - start_time) * 1000,
                    2
                )

                with self.result_lock:

                    self.latest_result = result

                    self.overlay = {
                        "face_locations": result.get(
                            "face_locations", []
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
            result = self.latest_result.copy()

        if self.running and result.get("status") == "stopped":

            result = {
                "status": "running",
                "message": "Camera is running.",
                "display_text": "Waiting for student..."
            }

        return result

    # =====================================
    # VIDEO STREAM
    # =====================================

    def generate_frames(self):

        last_sequence = -1

        while self.running and not self.stop_event.is_set():

            with self.frame_lock:

                frame = self.latest_jpeg
                sequence = self.latest_jpeg_seq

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

            self.stop_event.set()
            self.new_frame_event.set()

            for thread in (
                self.capture_thread,
                self.preview_thread,
                self.processing_thread
            ):

                if thread and thread.is_alive():
                    thread.join(timeout=3)

            threads_alive = any(
                thread and thread.is_alive()
                for thread in (
                    self.capture_thread,
                    self.preview_thread,
                    self.processing_thread
                )
            )

            if threads_alive:

                raise RuntimeError(
                    "Camera is still stopping. Please wait before restarting."
                )

            if self.camera is not None:
                release_camera(self.camera)
                self.camera = None

            self.capture_thread = None
            self.preview_thread = None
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
                    "message": "Camera is not running.",
                    "display_text": "Camera is currently stopped."
                }

                self.overlay = {
                    "face_locations": [],
                    "display_text": ""
                }

            self.frame_ready_event.clear()
            self.new_frame_event.clear()

            self.running = False
