
from recognition.face_detector import detect_faces
from recognition.recognition_engine import RecognitionEngine

from liveness.liveness_engine import LivenessEngine

from services.decision_service import AttendanceDecision


class AttendancePipeline:

    def __init__(self):

        self.recognition_engine = RecognitionEngine()

        self.liveness_engine = LivenessEngine()

        self.attendance_decision = AttendanceDecision(
            stable_time=2
        )

        # Track the student currently in front of camera
        self.current_student_id = None

    def reset_current_student(self):

        self.liveness_engine.reset()
        self.attendance_decision.process(None)

        self.current_student_id = None

    def process_frame(self, frame):

        # Step 1: Detect faces only once
        face_locations = detect_faces(frame)

        if len(face_locations) == 0:

            self.reset_current_student()

            return {
                "status": "waiting",
                "message": "Waiting for student...",
                "face_locations": [],
                "display_text": "No face detected"
            }

        if len(face_locations) > 1:

            self.reset_current_student()

            return {
                "status": "multiple_faces",
                "message": "Please show only one face.",
                "face_locations": face_locations,
                "display_text": "Multiple faces detected"
            }

        # Step 2: Recognize the student using existing face location
        student = self.recognition_engine.recognize(
            frame,
            face_locations
        )

        if student is None:

            self.reset_current_student()

            return {
                "status": "unknown",
                "message": "Student not recognized.",
                "face_locations": face_locations,
                "display_text": "Unknown Student"
            }

        student_id = student["student_id"]

        # Step 3: Reset liveness when a different student appears
        if student_id != self.current_student_id:

            self.reset_current_student()
            self.current_student_id = student_id

        # Step 4: Verify liveness
        liveness_result = self.liveness_engine.verify(
            frame,
            face_locations[0]
        )

        if not liveness_result["verified"]:

            return {
                "status": "liveness",
                "message": liveness_result["message"],
                "student": student["name"],
                "student_id": student_id,
                "face_locations": face_locations,
                "display_text": (
                    f'{student["name"]} - '
                    f'{liveness_result["message"]}'
                )
            }

        # Step 5: Attendance decision
        attendance_result = self.attendance_decision.process(
            student
        )

        if attendance_result is None:
            attendance_result = {
                "success": False,
                "message": "Verifying student..."
            }

        attendance_done = attendance_result.get(
            "success", False
        )

        if attendance_done:
            display_text = f'{student["name"]} - Attendance Done'
        else:
            display_text = f'{student["name"]} - Verifying...'

        return {
            "status": "recognized",
            "student": student["name"],
            "student_id": student_id,
            "attendance": attendance_result,
            "face_locations": face_locations,
            "display_text": display_text
        }

    def reload_students(self):

        self.recognition_engine.load_registered_students()
