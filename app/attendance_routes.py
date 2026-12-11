
from datetime import date

from flask import Blueprint, render_template

from app.auth import login_required

from database.attendance_queries import get_attendance_by_date


attendance_bp = Blueprint(
    "attendance",
    __name__
)


@attendance_bp.route("/attendance")
@login_required
def attendance_history():

    today = date.today()

    attendance_records = get_attendance_by_date(today)

    return render_template(
        "attendance.html",
        attendance_records=attendance_records,
        attendance_date=today
    )
