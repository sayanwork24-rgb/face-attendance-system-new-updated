
from database.connection import get_connection


def add_student(
    student_id,
    name,
    department,
    course,
    year,
    section,
    face_encoding
):

    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO students
            (
                student_id,
                name,
                department,
                course,
                year,
                section,
                face_encoding
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            student_id,
            name,
            department,
            course,
            year,
            section,
            face_encoding
        )

        cursor.execute(query, values)
        connection.commit()

        return cursor.lastrowid

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_student_by_id(student_id):

    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM students
            WHERE student_id = %s
        """

        cursor.execute(query, (student_id,))

        return cursor.fetchone()

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_all_students():

    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                id,
                student_id,
                name,
                department,
                course,
                year,
                section,
                created_at
            FROM students
            ORDER BY id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        connection.close()


def student_exists(student_id):

    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            SELECT id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """

        cursor.execute(query, (student_id,))

        return cursor.fetchone() is not None

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_all_students_with_encoding():

    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                student_id,
                name,
                department,
                course,
                year,
                section,
                face_encoding
            FROM students
            WHERE face_encoding IS NOT NULL
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        connection.close()
