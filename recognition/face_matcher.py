import face_recognition
import numpy as np


def match_face(known_encodings, unknown_encoding, tolerance=0.45):
    """
    Compare an unknown face with registered face encodings.

    Returns:
        index (int): Best matching face index.
        None: If no match is found.
    """

    if unknown_encoding is None:
        return None

    if not known_encodings:
        return None

    distances = face_recognition.face_distance(
        known_encodings,
        unknown_encoding
    )

    best_match_index = int(np.argmin(distances))

    if distances[best_match_index] <= tolerance:
        return best_match_index

    return None