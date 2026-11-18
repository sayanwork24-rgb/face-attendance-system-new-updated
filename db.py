import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="smart_attendance"
)

cursor = db.cursor()

print("✅ MySQL Connected Successfully")