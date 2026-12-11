
import time

from liveness.passive_liveness import check_frame_quality
from liveness.challenge_response import BlinkChallenge


class LivenessEngine:

    def __init__(self):

        self.blink_challenge = BlinkChallenge(timeout=5)

    def verify(self, frame, face_location):

        # Step 1: Check frame quality
        quality_ok = check_frame_quality(
            frame,
            face_location
        )

        if not quality_ok:
            return {
                "verified": False,
                "message": "Poor image quality."
            }

        # Step 2: Active blink challenge
        blink_ok = self.blink_challenge.update(
            frame,
            face_location
        )

        if blink_ok:
            return {
                "verified": True,
                "message": "Liveness verified."
            }

        # Step 3: Check timeout
        start_time = self.blink_challenge.start_time

        if start_time is not None:

            elapsed = time.monotonic() - start_time

            if elapsed > self.blink_challenge.timeout:

                self.reset()

                return {
                    "verified": False,
                    "message": "Liveness challenge failed."
                }

        return {
            "verified": False,
            "message": "Please blink your eyes."
        }

    def reset(self):

        self.blink_challenge.reset()
