import pickle

from database.student_queries import (
    add_student,
    student_exists
)


def register_student(
    student_id,
    name,
    department,
    course,
    year,
    section,
    face_encoding
):
    # Validate required fields
    if not all([
        student_id,
        name,
        department,
        course,
        year,
        section
    ]):
        raise ValueError(
            "All student information fields are required."
        )

    # Validate face encoding
    if face_encoding is None:
        raise ValueError(
            "Face encoding is required."
        )

    # Check duplicate Student ID
    if student_exists(student_id):
        raise ValueError(
            f"Student ID {student_id} is already registered."
        )

    # Convert NumPy encoding into binary data
    encoded_data = pickle.dumps(face_encoding)

    # Save student information
    student_db_id = add_student(
        student_id=student_id,
        name=name,
        department=department,
        course=course,
        year=year,
        section=section,
        face_encoding=encoded_data
    )

    return student_db_id