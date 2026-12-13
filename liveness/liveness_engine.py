
from liveness.passive_liveness import check_frame_quality


class LivenessEngine:

    def verify(self, frame, face_location):

        quality_ok = check_frame_quality(
            frame,
            face_location
        )

        if not quality_ok:
            return {
                "verified": False,
                "message": "Poor image quality."
            }

        return {
            "verified": True,
            "message": "Image quality verified."
        }

    def reset(self):
        pass
