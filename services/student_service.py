
import pickle
import numpy as np

from database.student_queries import (
    add_student,
    student_exists,
    get_all_students_with_encoding
)

from recognition.face_matcher import match_face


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

    # Convert encoding into NumPy array
    new_encoding = np.asarray(
        face_encoding,
        dtype=np.float64
    )

    if new_encoding.shape != (128,):
        raise ValueError(
            "Invalid face encoding. Expected 128 values."
        )

    if not np.all(np.isfinite(new_encoding)):
        raise ValueError(
            "Invalid face encoding values."
        )

    # Check duplicate Student ID
    if student_exists(student_id):
        raise ValueError(
            f"Student ID {student_id} is already registered."
        )

    # =====================================
    # CHECK DUPLICATE FACE
    # =====================================

    records = get_all_students_with_encoding()

    known_encodings = []
    matched_students = []

    for student in records:

        try:

            stored_encoding = pickle.loads(
                bytes(student["face_encoding"])
            )

            stored_encoding = np.asarray(
                stored_encoding,
                dtype=np.float64
            )

            if (
                stored_encoding.shape == (128,)
                and np.all(np.isfinite(stored_encoding))
            ):

                known_encodings.append(stored_encoding)
                matched_students.append(student)

        except Exception as error:

            print(
                f"Skipping invalid encoding for "
                f'{student.get("student_id")}: {error}'
            )

    # Compare new face with existing registered faces
    duplicate_index = match_face(
        known_encodings,
        new_encoding,
        tolerance=0.45
    )

    if duplicate_index is not None:

        existing_student = matched_students[duplicate_index]

        raise ValueError(
            "This face is already registered with Student ID "
            f'{existing_student["student_id"]} '
            f'({existing_student["name"]}). '
            "Please use the correct student record."
        )

    # =====================================
    # SAVE NEW STUDENT
    # =====================================

    encoded_data = pickle.dumps(new_encoding)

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
