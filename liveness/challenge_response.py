
import time

import cv2
import numpy as np
import face_recognition


class BlinkChallenge:

    def __init__(self, timeout=5):

        self.timeout = timeout
        self.start_time = None
        self.eye_closed = False
        self.verified = False

    def eye_aspect_ratio(self, eye):

        eye = np.asarray(eye)

        vertical_1 = np.linalg.norm(eye[1] - eye[5])
        vertical_2 = np.linalg.norm(eye[2] - eye[4])
        horizontal = np.linalg.norm(eye[0] - eye[3])

        if horizontal == 0:
            return 0

        return (
            vertical_1 + vertical_2
        ) / (2.0 * horizontal)

    def update(self, frame, face_location):

        if self.verified:
            return True

        if frame is None or face_location is None:
            return False

        current_time = time.monotonic()

        if self.start_time is None:
            self.start_time = current_time

        if current_time - self.start_time > self.timeout:
            return False

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # Reuse the detected face location.
        landmarks = face_recognition.face_landmarks(
            rgb_frame,
            face_locations=[face_location]
        )

        if len(landmarks) != 1:
            return False

        left_eye = landmarks[0].get("left_eye")
        right_eye = landmarks[0].get("right_eye")

        if not left_eye or not right_eye:
            return False

        left_ear = self.eye_aspect_ratio(left_eye)
        right_ear = self.eye_aspect_ratio(right_eye)

        ear = (left_ear + right_ear) / 2.0

        if ear < 0.20:
            self.eye_closed = True

        elif self.eye_closed and ear >= 0.23:
            self.verified = True
            return True

        return False

    def reset(self):

        self.start_time = None
        self.eye_closed = False
        self.verified = False
