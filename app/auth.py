
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from functools import wraps
from config import Config


auth_bp = Blueprint("auth", __name__)


# =========================
# Login Required Decorator
# =========================

def login_required(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return redirect(url_for("auth.login"))

        return func(*args, **kwargs)

    return wrapper


# =========================
# Admin Login
# =========================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        if (
            username == Config.ADMIN_USERNAME
            and password == Config.ADMIN_PASSWORD
            and Config.ADMIN_PASSWORD
        ):

            session.clear()

            session["admin_logged_in"] = True

            return redirect(
                url_for("dashboard.dashboard")
            )

        flash("Invalid username or password.")

    return render_template("login.html")


# =========================
# Admin Logout
# =========================

@auth_bp.route("/logout")
@login_required
def logout():

    session.clear()

    return redirect(
        url_for("auth.login")
    )
