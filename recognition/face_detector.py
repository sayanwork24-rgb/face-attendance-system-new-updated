
import cv2
import face_recognition


def detect_faces(frame):

    if frame is None:
        return []

    # Resize frame to 50% for faster face detection
    small_frame = cv2.resize(
        frame,
        (0, 0),
        fx=0.5,
        fy=0.5,
        interpolation=cv2.INTER_LINEAR
    )

    rgb_small_frame = cv2.cvtColor(
        small_frame,
        cv2.COLOR_BGR2RGB
    )

    # Detect faces on smaller frame
    small_locations = face_recognition.face_locations(
        rgb_small_frame,
        model="hog"
    )

    # Convert coordinates back to original frame size
    face_locations = []

    for top, right, bottom, left in small_locations:

        face_locations.append((
            top * 2,
            right * 2,
            bottom * 2,
            left * 2
        ))

    return face_locations
