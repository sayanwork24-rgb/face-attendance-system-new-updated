from flask import Flask, render_template_string, request, redirect, url_for, session
import mysql.connector
import pandas as pd
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import os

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
# CREATE STATIC FOLDER
# =========================
if not os.path.exists("static"):
    os.makedirs("static")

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

            return redirect(url_for("dashboard"))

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
                background: linear-gradient(135deg,#1e3c72,#2a5298);
                height:100vh;
                display:flex;
                justify-content:center;
                align-items:center;
            }

            .login-box{
                background:white;
                padding:40px;
                border-radius:20px;
                width:400px;
                box-shadow:0 10px 30px rgba(0,0,0,0.3);
            }

            .btn-custom{
                background:#1e3c72;
                color:white;
            }

        </style>

    </head>

    <body>

        <div class="login-box">

            <h2 class="text-center mb-4">
                🎓 Smart Attendance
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
# DASHBOARD
# =========================
@app.route("/")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    # =========================
    # FETCH DATA
    # =========================
    students_df = pd.read_sql("SELECT * FROM students", db)

    # =========================
    # FILTER SYSTEM
    # =========================
    selected_department = request.args.get("department")
    selected_course = request.args.get("course")
    selected_date = request.args.get("date")

    query = "SELECT * FROM attendance WHERE 1=1"

    if selected_department:
        query += f" AND department='{selected_department}'"

    if selected_course:
        query += f" AND course='{selected_course}'"

    if selected_date:
        query += f" AND date='{selected_date}'"

    attendance_df = pd.read_sql(query, db)

    # =========================
    # COUNTS
    # =========================
    total_students = len(students_df)

    total_attendance = len(attendance_df)

    today_attendance = (
        attendance_df["student_id"].nunique()
        if not attendance_df.empty else 0
    )

    department_count = (
        students_df["department"].nunique()
        if not students_df.empty else 0
    )

    course_count = (
        students_df["course"].nunique()
        if not students_df.empty else 0
    )

    department_list = (
        students_df["department"].dropna().unique()
        if not students_df.empty else []
    )

    course_list = (
        students_df["course"].dropna().unique()
        if not students_df.empty else []
    )

    # =========================
    # GRAPH
    # =========================
    graph_html = ""

    if not attendance_df.empty:

        attendance_count = attendance_df["name"].value_counts()

        plt.figure(figsize=(8,4))

        attendance_count.plot(kind='bar')

        plt.title("Attendance Analytics")

        plt.xlabel("Students")

        plt.ylabel("Attendance Count")

        plt.tight_layout()

        plt.savefig("static/graph.png")

        plt.close()

        graph_html = """

        <div class="card shadow-lg border-0 mt-4">

            <div class="card-body">

                <h4 class="mb-3">
                    📊 Attendance Graph
                </h4>

                <img src="/static/graph.png"
                     class="img-fluid rounded">

            </div>

        </div>

        """

    # =========================
    # TABLE
    # =========================
    table_html = attendance_df.to_html(
        classes="table table-hover table-bordered",
        index=False
    ) if not attendance_df.empty else """

    <div class="alert alert-warning">
        No Attendance Data Found
    </div>

    """

    return render_template_string(f"""

    <!DOCTYPE html>
    <html>

    <head>

        <title>Smart Attendance Dashboard</title>

        <meta name="viewport" content="width=device-width, initial-scale=1">

        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"
              rel="stylesheet">

        <style>

            body {{
                background:#f4f6f9;
                font-family:Arial;
            }}

            .sidebar {{
                width:250px;
                height:100vh;
                position:fixed;
                background:linear-gradient(180deg,#141e30,#243b55);
                padding-top:20px;
                color:white;
            }}

            .sidebar h2 {{
                text-align:center;
                margin-bottom:40px;
            }}

            .sidebar a {{
                display:block;
                color:white;
                padding:15px 25px;
                text-decoration:none;
                transition:0.3s;
            }}

            .sidebar a:hover {{
                background:rgba(255,255,255,0.15);
                padding-left:35px;
            }}

            .main {{
                margin-left:260px;
                padding:30px;
            }}

            .card-custom {{

                border:none;
                border-radius:20px;

                color:white;

                padding:25px;

                box-shadow:0 8px 20px rgba(0,0,0,0.15);

                transition:0.4s ease;

                position:relative;

                overflow:hidden;

                z-index:1;
            }}

            .card-custom::before{{

                content:"";

                position:absolute;

                inset:0;

                background:rgba(2,27,90,1.12);

                transform:translateY(100%);

                transition:0.4s ease;

                z-index:-1;
            }}

            .card-custom:hover::before{{

                transform:translateY(0%);
            }}

            .card-custom:hover{{

                transform:
                    translateY(-8px)
                    scale(1.02);

                box-shadow:
                    0 15px 35px rgba(0,0,0,0.25);
            }}

            .bg1 {{
                background:linear-gradient(135deg,#667eea,#764ba2);
            }}

            .bg2 {{
                background:linear-gradient(135deg,#11998e,#38ef7d);
            }}

            .bg3 {{
                background:linear-gradient(135deg,#fc4a1a,#f7b733);
            }}

            .bg4 {{
                background:linear-gradient(135deg,#ee0979,#ff6a00);
            }}

            .table {{
                background:white;
                border-radius:15px;
                overflow:hidden;
            }}

            .table th {{
                background:#243b55;
                color:white;
            }}

            .dashboard-title {{
                font-weight:bold;
            }}

            .custom-dropdown{{
                position:relative;
            }}

            .dropdown-card{{
                cursor:pointer;
            }}

            .dropdown-content{{

                position:absolute;

                top:115%;

                left:0;

                width:100%;

                background:linear-gradient(
                    180deg,
                    #1e293b,
                    #0f172a
                );

                border-radius:18px;

                overflow:hidden;

                opacity:0;

                visibility:hidden;

                transform:
                    translateY(15px)
                    scale(0.95);

                transition:0.35s ease;

                z-index:999;

                box-shadow:
                    0 15px 40px rgba(0,0,0,0.35);

                border:1px solid rgba(255,255,255,0.08);
            }}

            .custom-dropdown:hover .dropdown-content{{

                opacity:1;

                visibility:visible;

                transform:
                    translateY(0)
                    scale(1);
            }}

            .dropdown-content a{{

                display:block;

                padding:16px 20px;

                color:white;

                text-decoration:none;

                font-weight:600;

                transition:0.3s;

                border-bottom:
                    1px solid rgba(255,255,255,0.05);
            }}

            .dropdown-content a:hover{{

                background:
                    linear-gradient(
                        90deg,
                        rgba(255,255,255,0.12),
                        rgba(255,255,255,0.03)
                    );

                padding-left:30px;

                color:#38ef7d;
            }}

 /* =========================
   PREMIUM DATE PICKER
========================= */

.top-bar{{

    display:flex;
    justify-content:space-between;
    align-items:center;
    flex-wrap:wrap;
    gap:20px;
    margin-bottom:30px;
}}

.date-form{{

    display:flex;
    align-items:center;
    gap:12px;
}}

.date-container{{

    position:relative;
}}

.date-input{{

    background:white;

    border:none;

    outline:none;

    padding:14px 18px;

    width:220px;

    border-radius:18px;

    font-size:15px;

    font-weight:600;

    color:#1e293b;

    box-shadow:
        0 8px 20px rgba(0,0,0,0.08);

    transition:0.3s ease;

    cursor:pointer;
}}

.date-input:hover{{

    transform:translateY(-2px);

    box-shadow:
        0 12px 25px rgba(102,126,234,0.25);
}}

.date-input:focus{{

    box-shadow:
        0 0 0 4px rgba(102,126,234,0.2);
}}

.check-btn{{

    border:none;

    background:
        linear-gradient(
            135deg,
            #667eea,
            #764ba2
        );

    color:white;

    padding:14px 24px;

    border-radius:18px;

    font-weight:bold;

    transition:0.3s ease;

    box-shadow:
        0 10px 25px rgba(102,126,234,0.35);
}}

.check-btn:hover{{

    transform:
        translateY(-3px)
        scale(1.03);

    box-shadow:
        0 15px 35px rgba(102,126,234,0.45);
}}                          

        </style>

    </head>

    <body>

        <!-- SIDEBAR -->

        <div class="sidebar">

            <h2>🎓 Smart Attendance</h2>

            <a href="/">🏠 Dashboard</a>

            <a href="#attendance">📋 Attendance</a>

            <a href="#graph">📊 Graph</a>

            <a href="/logout">🚪 Logout</a>

        </div>

        <!-- MAIN -->

        <div class="main">

            <!-- TOP BAR -->

      <div class="top-bar">

    <h2 class="dashboard-title">
        Welcome Admin 👋
    </h2>

    <form method="GET" class="date-form">

        <div class="date-container">

            <input
                type="date"
                name="date"
                class="date-input"
                value="{selected_date if selected_date else ''}"
            >

        </div>

        <button
            type="submit"
            class="check-btn"
        >
            Check
        </button>

    </form>

</div>

            <!-- CARDS -->

            <div class="row g-4">

                <!-- TOTAL STUDENTS -->

                <div class="col-md-3">

                    <div class="card-custom bg1">

                        <h5>Total Students</h5>

                        <h2>{total_students}</h2>

                    </div>

                </div>

                <!-- ATTENDANCE -->

                <div class="col-md-3">

                    <div class="card-custom bg2">

                        <h5>Attendance</h5>

                        <h2>{today_attendance}</h2>

                    

                    </div>

                </div>

                <!-- DEPARTMENT -->

                <div class="col-md-3">

                    <div class="custom-dropdown">

                        <div class="card-custom bg3 dropdown-card">

                            <h5>Departments</h5>

                            <h2>{department_count}</h2>

                        </div>

                        <div class="dropdown-content">

                            {
                                "".join(
                                    [
                                        f'''
                                        <a href="/?department={dept}">
                                            {dept}
                                        </a>
                                        '''
                                        for dept in department_list
                                    ]
                                )
                            }

                        </div>

                    </div>

                </div>

                <!-- COURSE -->

                <div class="col-md-3">

                    <div class="custom-dropdown">

                        <div class="card-custom bg4 dropdown-card">

                            <h5>Courses</h5>

                            <h2>{course_count}</h2>

                        </div>

                        <div class="dropdown-content">

                            {
                                "".join(
                                    [
                                        f'''
                                        <a href="/?course={course}">
                                            {course}
                                        </a>
                                        '''
                                        for course in course_list
                                    ]
                                )
                            }

                        </div>

                    </div>

                </div>

            </div>

            <!-- GRAPH -->

            <div id="graph">
                {graph_html}
            </div>

            <!-- TABLE -->

            <div class="card shadow-lg border-0 mt-4"
                 id="attendance">

                <div class="card-body">

                    <h4 class="mb-3">
                        📋 Attendance Records
                    </h4>

                    <div class="table-responsive">

                        {table_html}

                    </div>

                </div>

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