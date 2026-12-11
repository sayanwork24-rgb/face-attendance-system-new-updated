
from database.connection import get_connection


def mark_attendance(
    student_id,
    name,
    department,
    course,
    year,
    section
):
    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        # Check whether attendance already exists today
        check_query = """
            SELECT id
            FROM attendance
            WHERE student_id = %s
              AND date = CURDATE()
            LIMIT 1
        """

        cursor.execute(check_query, (student_id,))

        if cursor.fetchone():
            return False

        # Insert attendance
        insert_query = """
            INSERT INTO attendance
            (
                student_id,
                name,
                department,
                course,
                year,
                section,
                date,
                time
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                CURDATE(), CURTIME()
            )
        """

        values = (
            student_id,
            name,
            department,
            course,
            year,
            section
        )

        cursor.execute(insert_query, values)
        connection.commit()

        return True

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_attendance_by_date(attendance_date):
    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM attendance
            WHERE date = %s
            ORDER BY time DESC
        """

        cursor.execute(query, (attendance_date,))

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_student_attendance(student_id):
    connection = get_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM attendance
            WHERE student_id = %s
            ORDER BY date DESC, time DESC
        """

        cursor.execute(query, (student_id,))

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        connection.close()
