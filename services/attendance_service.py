from database.attendance_queries import (
    mark_attendance
)


def process_attendance(student):
    """
    Process attendance for a recognized student.
    """

    if student is None:
        return {
            "success": False,
            "message": "No student recognized."
        }

    try:
        result = mark_attendance(
            student_id=student["student_id"],
            name=student["name"],
            department=student["department"],
            course=student["course"],
            year=student["year"],
            section=student["section"]
        )

        if result:
            return {
                "success": True,
                "message": "Attendance marked successfully.",
                "student_name": student["name"]
            }

        return {
            "success": False,
            "message": "Attendance already marked today.",
            "student_name": student["name"]
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"Attendance error: {e}"
        }