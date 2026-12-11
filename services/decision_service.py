
import time

from services.attendance_service import process_attendance


class AttendanceDecision:

    def __init__(self, stable_time=2):

        self.stable_time = stable_time

        # Students currently being verified
        self.recognized_students = {}

        # Attendance already processed during this worker session
        self.completed_students = {}

    def process(self, student):

        if student is None:
            # Reset pending verification only.
            # Do not clear completed attendance.
            self.recognized_students.clear()
            return None

        student_id = student["student_id"]

        # Avoid repeated database queries
        if student_id in self.completed_students:
            return self.completed_students[student_id]

        current_time = time.monotonic()

        if student_id not in self.recognized_students:

            self.recognized_students[student_id] = current_time

            return {
                "success": False,
                "message": "Verifying student..."
            }

        elapsed_time = (
            current_time -
            self.recognized_students[student_id]
        )

        if elapsed_time >= self.stable_time:

            result = process_attendance(student)

            # Cache the result to prevent repeated DB queries
            self.completed_students[student_id] = result

            self.recognized_students.pop(
                student_id,
                None
            )

            return result

        return {
            "success": False,
            "message": "Verifying student..."
        }
