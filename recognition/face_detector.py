
import cv2
import face_recognition


DETECTION_SCALE = 0.5


def detect_faces(frame):

    if frame is None:
        return []

    height, width = frame.shape[:2]

    small_width = int(width * DETECTION_SCALE)
    small_height = int(height * DETECTION_SCALE)

    if small_width <= 0 or small_height <= 0:
        return []

    small_frame = cv2.resize(
        frame,
        (small_width, small_height),
        interpolation=cv2.INTER_AREA
    )

    rgb_small_frame = cv2.cvtColor(
        small_frame,
        cv2.COLOR_BGR2RGB
    )

    small_locations = face_recognition.face_locations(
        rgb_small_frame,
        model="hog"
    )

    scale_x = width / small_width
    scale_y = height / small_height

    face_locations = []

    for top, right, bottom, left in small_locations:

        face_locations.append((
            int(top * scale_y),
            int(right * scale_x),
            int(bottom * scale_y),
            int(left * scale_x)
        ))

    return face_locations
