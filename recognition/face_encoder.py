
import cv2
import face_recognition
import numpy as np
import traceback


def generate_face_encoding(frame, face_locations=None):

    print("\n========== IMAGE DEBUG ==========")

    try:
        # Check image
        if frame is None:
            raise ValueError("Invalid image frame.")

        frame = np.asarray(frame)

        print("Original Shape:", frame.shape)
        print("Original Dtype:", frame.dtype)
        print("Dimensions:", frame.ndim)

        if frame.ndim == 3:
            print("Channels:", frame.shape[2])

        # Validate image
        if frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError(
                f"Invalid image shape: {frame.shape}"
            )

        # Ensure uint8
        if frame.dtype != np.uint8:
            frame = np.clip(
                frame, 0, 255
            ).astype(np.uint8)

        frame = np.ascontiguousarray(frame)

        # Resize image
        small_frame = cv2.resize(
            frame,
            (0, 0),
            fx=0.5,
            fy=0.5,
            interpolation=cv2.INTER_LINEAR
        )

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(
            small_frame,
            cv2.COLOR_BGR2RGB
        )

        rgb_frame = np.ascontiguousarray(
            rgb_frame,
            dtype=np.uint8
        )

        print("\n========== RGB DEBUG ==========")
        print("RGB Shape:", rgb_frame.shape)
        print("RGB Dtype:", rgb_frame.dtype)
        print("RGB Contiguous:", rgb_frame.flags["C_CONTIGUOUS"])

        # STEP 1: Face Detection
        print("\nSTEP 1: Starting face detection...")

        try:
            if face_locations is None:
                face_locations = face_recognition.face_locations(
                    rgb_frame,
                    model="hog"
                )
            else:
                face_locations = [
                    (
                        top // 2,
                        right // 2,
                        bottom // 2,
                        left // 2
                    )
                    for top, right, bottom, left in face_locations
                ]

            print("STEP 1 SUCCESS")
            print("Detected Faces:", len(face_locations))
            print("Face Locations:", face_locations)

        except Exception as e:
            print("STEP 1 FAILED:", repr(e))
            traceback.print_exc()
            raise

        if len(face_locations) != 1:
            print("Exactly one face is required.")
            return None

        # STEP 2: Face Encoding
        print("\nSTEP 2: Starting face encoding...")

        try:
            face_encodings = face_recognition.face_encodings(
                rgb_frame,
                known_face_locations=face_locations,
                num_jitters=1,
                model="small"
            )

            print("STEP 2 SUCCESS")

        except Exception as e:
            print("STEP 2 FAILED:", repr(e))
            traceback.print_exc()
            raise

        if not face_encodings:
            print("No face encoding generated.")
            return None

        print("Face Encoding Generated Successfully!")

        return np.asarray(
            face_encodings[0],
            dtype=np.float64
        )

    except Exception:
        print("\n========== FACE ENCODER ERROR ==========")
        traceback.print_exc()
        raise
