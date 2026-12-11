
import cv2
import numpy as np

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.auth import login_required

from recognition.face_encoder import generate_face_encoding

from services.student_service import register_student

from database.student_queries import get_all_students


student_bp = Blueprint("student", __name__)


# =========================
# Student Registration
# =========================

@student_bp.route("/students/register", methods=["GET", "POST"])
@login_required
def register():

    if request.method == "POST":

        try:
            student_id = request.form.get("student_id", "").strip()
            name = request.form.get("name", "").strip()
            department = request.form.get("department", "").strip()
            course = request.form.get("course", "").strip()
            year = request.form.get("year", "").strip()
            section = request.form.get("section", "").strip()

            image_file = request.files.get("face_image")

            if not image_file or not image_file.filename:
                raise ValueError("Please upload a face image.")

            image_bytes = image_file.read()

            frame = cv2.imdecode(
                np.frombuffer(image_bytes, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            if frame is None:
                raise ValueError("Invalid image file.")

            face_encoding = generate_face_encoding(frame)

            if face_encoding is None:
                raise ValueError(
                    "Exactly one clear face must be visible in the image."
                )

            register_student(
                student_id=student_id,
                name=name,
                department=department,
                course=course,
                year=year,
                section=section,
                face_encoding=face_encoding
            )

            flash("Student registered successfully!")
            return redirect(url_for("student.students"))

        except Exception as e:
            flash(str(e))

    return render_template("student_registration.html")


# =========================
# Student List
# =========================

@student_bp.route("/students")
@login_required
def students():

    student_list = get_all_students()

    return render_template(
        "students.html",
        students=student_list
    )
