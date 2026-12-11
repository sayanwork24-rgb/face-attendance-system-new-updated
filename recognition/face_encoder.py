
import cv2
import face_recognition
import numpy as np


def generate_face_encoding(frame, face_locations=None):

    if frame is None:
        raise ValueError("Invalid image frame.")

    # Resize frame to 50%
    small_frame = cv2.resize(
        frame,
        (0, 0),
        fx=0.5,
        fy=0.5,
        interpolation=cv2.INTER_LINEAR
    )

    rgb_frame = cv2.cvtColor(
        small_frame,
        cv2.COLOR_BGR2RGB
    )

    # Detect faces if locations are not provided
    if face_locations is None:

        face_locations = face_recognition.face_locations(
            rgb_frame,
            model="hog"
        )

    else:

        # Convert original coordinates to resized coordinates
        face_locations = [
            (
                top // 2,
                right // 2,
                bottom // 2,
                left // 2
            )
            for top, right, bottom, left in face_locations
        ]

    if len(face_locations) != 1:
        return None

    face_encodings = face_recognition.face_encodings(
        rgb_frame,
        known_face_locations=face_locations,
        num_jitters=1,
        model="small"
    )

    if not face_encodings:
        return None

    return np.asarray(
        face_encodings[0],
        dtype=np.float64
    )
