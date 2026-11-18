from flask import Flask, request, redirect, url_for, session, render_template_string
import mysql.connector
import cv2
import face_recognition
import pickle

app = Flask(__name__)

app.secret_key = "smart_attendance_secret"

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
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":

            session["user"] = username

            return redirect(url_for("add_student"))

        else:

            return "<h2>Wrong Username or Password</h2>"

    return render_template_string("""

    <!DOCTYPE html>
    <html>

    <head>

        <title>Login</title>

        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

        <style>

            body{
                background: linear-gradient(135deg,#141e30,#243b55);
                height:100vh;
                display:flex;
                justify-content:center;
                align-items:center;
            }

            .login-box{
                background:white;
                width:400px;
                padding:40px;
                border-radius:20px;
                box-shadow:0 10px 30px rgba(0,0,0,0.3);
            }

            .btn-custom{
                background:#243b55;
                color:white;
            }

        </style>

    </head>

    <body>

        <div class="login-box">

            <h2 class="text-center mb-4">
                🎓 Student Panel Login
            </h2>

            <form method="POST">

                <input type="text"
                       name="username"
                       class="form-control mb-3"
                       placeholder="Username"
                       required>

                <input type="password"
                       name="password"
                       class="form-control mb-3"
                       placeholder="Password"
                       required>

                <button class="btn btn-custom w-100">
                    Login
                </button>

            </form>

        </div>

    </body>

    </html>

    """)

# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

# =========================
# ADD STUDENT
# =========================
@app.route("/", methods=["GET", "POST"])
def add_student():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        student_id = request.form["student_id"]
        name = request.form["name"]
        department = request.form["department"]
        course = request.form["course"]
        year = request.form["year"]
        section = request.form["section"]

        # =========================
        # CAMERA
        # =========================
        video = cv2.VideoCapture(0)

        face_encoding_data = None

        while True:

            ret, frame = video.read()

            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            faces = face_recognition.face_locations(rgb)

            encodings = face_recognition.face_encodings(rgb, faces)

            for encoding in encodings:

                face_encoding_data = pickle.dumps(encoding)

                cv2.putText(
                    frame,
                    "Press S to Save Face",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),
                    2
                )

            cv2.imshow("Student Registration", frame)

            key = cv2.waitKey(1)

            if key == ord("s") and face_encoding_data is not None:
                break

        video.release()

        cv2.destroyAllWindows()

        # =========================
        # SAVE TO MYSQL
        # =========================
        sql = """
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
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        """

        values = (
            student_id,
            name,
            department,
            course,
            year,
            section,
            face_encoding_data
        )

        cursor.execute(sql, values)

        db.commit()

        return render_template_string("""

        <!DOCTYPE html>
        <html>

        <head>

            <title>Success</title>

            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

            <style>

                body{
                    background:linear-gradient(135deg,#11998e,#38ef7d);
                    height:100vh;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                }

                .success-box{
                    background:white;
                    padding:50px;
                    border-radius:20px;
                    text-align:center;
                    box-shadow:0 10px 30px rgba(0,0,0,0.3);
                }

            </style>

        </head>

        <body>

            <div class="success-box">

                <h1>✅ Student Registered Successfully</h1>

                <br>

                <a href="/" class="btn btn-success">
                    Add Another Student
                </a>

            </div>

        </body>

        </html>

        """)

    return render_template_string("""

    <!DOCTYPE html>
    <html>

    <head>

        <title>Student Registration</title>

        <meta name="viewport" content="width=device-width, initial-scale=1">

        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

        <style>

            body{
                background:#f4f6f9;
                font-family:Arial;
            }

            .sidebar{
                width:250px;
                height:100vh;
                position:fixed;
                background:linear-gradient(180deg,#141e30,#243b55);
                color:white;
                padding-top:20px;
            }

            .sidebar h2{
                text-align:center;
                margin-bottom:40px;
            }

            .sidebar a{
                display:block;
                color:white;
                padding:15px 25px;
                text-decoration:none;
                transition:0.3s;
            }

            .sidebar a:hover{
                background:rgba(255,255,255,0.15);
                padding-left:35px;
            }

            .main{
                margin-left:260px;
                padding:40px;
            }

            .form-box{
                background:white;
                padding:40px;
                border-radius:20px;
                box-shadow:0 8px 20px rgba(0,0,0,0.15);
            }

            .btn-custom{
                background:linear-gradient(135deg,#667eea,#764ba2);
                color:white;
                border:none;
                padding:12px;
                font-size:18px;
                border-radius:10px;
            }

            .btn-custom:hover{
                opacity:0.9;
            }

            h2{
                font-weight:bold;
            }

        </style>

    </head>

    <body>

        <!-- SIDEBAR -->

        <div class="sidebar">

            <h2>🎓 Smart Attendance</h2>

            <a href="/">➕ Add Student</a>

            <a href="/logout">🚪 Logout</a>

        </div>

        <!-- MAIN -->

        <div class="main">

            <div class="form-box">

                <h2 class="mb-4">
                    👨‍🎓 Student Registration
                </h2>

                <form method="POST">

                    <div class="row">

                        <div class="col-md-6 mb-3">

                            <label>Student ID</label>

                            <input type="text"
                                   name="student_id"
                                   class="form-control"
                                   required>

                        </div>

                        <div class="col-md-6 mb-3">

                            <label>Student Name</label>

                            <input type="text"
                                   name="name"
                                   class="form-control"
                                   required>

                        </div>

                    </div>

                    <div class="row">

                        <div class="col-md-6 mb-3">

                            <label>Department</label>

                            <input type="text"
                                   name="department"
                                   class="form-control"
                                   required>

                        </div>

                        <div class="col-md-6 mb-3">

                            <label>Course</label>

                            <input type="text"
                                   name="course"
                                   class="form-control"
                                   required>

                        </div>

                    </div>

                    <div class="row">

                        <div class="col-md-6 mb-3">

                            <label>Year</label>

                            <input type="text"
                                   name="year"
                                   class="form-control"
                                   required>

                        </div>

                        <div class="col-md-6 mb-3">

                            <label>Section</label>

                            <input type="text"
                                   name="section"
                                   class="form-control"
                                   required>

                        </div>

                    </div>

                    <button class="btn btn-custom w-100 mt-3">
                        📷 Register Student Face
                    </button>

                </form>

            </div>

        </div>

    </body>

    </html>

    """)

# =========================
# RUN
# =========================
if __name__ == "__main__":

    app.run(debug=True)