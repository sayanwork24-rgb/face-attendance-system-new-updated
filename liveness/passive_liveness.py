import cv2


def check_frame_quality(frame, face_location):
    """
    Check face image quality.

    Returns:
        True: If image quality is acceptable.
        False: If image is too dark or blurry.
    """

    if frame is None:
        return False

    top, right, bottom, left = face_location

    height, width = frame.shape[:2]

    # Validate face coordinates
    top = max(0, top)
    left = max(0, left)
    bottom = min(height, bottom)
    right = min(width, right)

    if bottom <= top or right <= left:
        return False

    face = frame[top:bottom, left:right]

    if face.size == 0:
        return False

    gray = cv2.cvtColor(
        face,
        cv2.COLOR_BGR2GRAY
    )

    # Check brightness
    brightness = gray.mean()

    if brightness < 40:
        return False

    # Check blur
    sharpness = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    if sharpness < 30:
        return False

    return True