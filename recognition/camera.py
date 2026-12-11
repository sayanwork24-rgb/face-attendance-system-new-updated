
import cv2


def open_camera(camera_index=0):

    camera = cv2.VideoCapture(
        camera_index,
        cv2.CAP_DSHOW
    )

    if not camera.isOpened():

        camera.release()

        raise RuntimeError(
            "Unable to open webcam. Please check camera connection."
        )

    # Request practical webcam resolution and FPS
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    camera.set(cv2.CAP_PROP_FPS, 30)

    # Reduce buffering to avoid old frames
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    # Read actual camera settings
    actual_width = int(
        camera.get(cv2.CAP_PROP_FRAME_WIDTH)
    )

    actual_height = int(
        camera.get(cv2.CAP_PROP_FRAME_HEIGHT)
    )

    actual_fps = camera.get(
        cv2.CAP_PROP_FPS
    )

    buffer_size = camera.get(
        cv2.CAP_PROP_BUFFERSIZE
    )

    print("\n========== CAMERA INFORMATION ==========")

    print(f"Resolution: {actual_width} x {actual_height}")
    print(f"Reported FPS: {actual_fps}")
    print(f"Buffer Size: {buffer_size}")

    print("=========================================\n")

    return camera


def release_camera(camera):

    if camera is not None:

        camera.release()
