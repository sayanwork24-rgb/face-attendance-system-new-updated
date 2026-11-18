import cv2
import face_recognition
import mysql.connector
import pickle
import numpy as np
import time
from datetime import datetime

# =========================
# MYSQL CONNECTION
# =========================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="smart_attendance"
)

cursor = db.cursor()

# =========================
# LOAD STUDENTS
# =========================
cursor.execute("""
SELECT
student_id,
name,
department,
course,
year,
section,
face_encoding
FROM students
""")

students = cursor.fetchall()

known_encodings = []
student_data = []

for student in students:

    encoding = pickle.loads(student[6])

    known_encodings.append(encoding)

    student_data.append({
        "student_id": student[0],
        "name": student[1],
        "department": student[2],
        "course": student[3],
        "year": student[4],
        "section": student[5]
    })

print(f"\n✅ Loaded {len(student_data)} students\n")

# =========================
# CAMERA
# =========================
video = cv2.VideoCapture(0)

# =========================
# SETTINGS
# =========================
last_name = None
start_time = None
required_time = 2

# =========================
# MAIN LOOP
# =========================
while True:

    ret, frame = video.read()

    if not ret:
        break

    # Resize for speed
    small_frame = cv2.resize(
        frame,
        (0, 0),
        fx=0.5,
        fy=0.5
    )

    rgb_small = cv2.cvtColor(
        small_frame,
        cv2.COLOR_BGR2RGB
    )

    # Face detection
    face_locations = face_recognition.face_locations(
        rgb_small,
        model="hog"
    )

    face_encodings = face_recognition.face_encodings(
        rgb_small,
        face_locations
    )

    detected_name = "Unknown"
    matched_student = None

    # =========================
    # FACE MATCHING
    # =========================
    for face_encoding in face_encodings:

        face_distances = face_recognition.face_distance(
            known_encodings,
            face_encoding
        )

        if len(face_distances) > 0:

            best_match_index = np.argmin(face_distances)

            # Accuracy threshold
            if face_distances[best_match_index] < 0.45:

                matched_student = student_data[best_match_index]

                detected_name = matched_student["name"]

    current_time = time.time()

    # =========================
    # STABLE DETECTION
    # =========================
    if detected_name == last_name and detected_name != "Unknown":

        if start_time is None:

            start_time = current_time

        elif current_time - start_time > required_time:

            # =========================
            # DATE & TIME
            # =========================
            current_date = datetime.now().strftime("%Y-%m-%d")

            current_clock = datetime.now().strftime("%H:%M:%S")

            # =========================
            # CHECK DUPLICATE
            # =========================
            check_sql = """
            SELECT * FROM attendance
            WHERE student_id=%s AND date=%s
            """

            cursor.execute(
                check_sql,
                (
                    matched_student["student_id"],
                    current_date
                )
            )

            already_exists = cursor.fetchone()

            # =========================
            # IF NOT EXISTS
            # =========================
            if already_exists:

                print(
                    f"\n⚠️ Attendance already marked today for {matched_student['name']}\n"
                )

            else:

                sql = """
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
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                """

                values = (
                    matched_student["student_id"],
                    matched_student["name"],
                    matched_student["department"],
                    matched_student["course"],
                    matched_student["year"],
                    matched_student["section"],
                    current_date,
                    current_clock
                )

                cursor.execute(sql, values)

                db.commit()

                print("\n========================")
                print("✅ ATTENDANCE MARKED")
                print("========================")
                print("Name:", matched_student["name"])
                print("ID:", matched_student["student_id"])
                print("Department:", matched_student["department"])
                print("Course:", matched_student["course"])
                print("Year:", matched_student["year"])
                print("Section:", matched_student["section"])
                print("Time:", current_clock)
                print("========================\n")

            # Reset
            start_time = None
            last_name = None

    else:

        last_name = detected_name

        start_time = current_time if detected_name != "Unknown" else None

    # =========================
    # DRAW UI
    # =========================
    for (top, right, bottom, left) in face_locations:

        # Resize back
        top *= 2
        right *= 2
        bottom *= 2
        left *= 2

        # Rectangle
        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )

        # Name
        cv2.putText(
            frame,
            detected_name,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    # =========================
    # SHOW CAMERA
    # =========================
    cv2.imshow(
        "Smart Attendance System",
        frame
    )

    # =========================
    # EXIT
    # =========================
    if cv2.waitKey(1) & 0xFF == ord("q"):

        break

# =========================
# CLOSE
# =========================
video.release()

cv2.destroyAllWindows()

cursor.close()

db.close()