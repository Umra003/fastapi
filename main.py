from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
app=FastAPI()


@app.get("/")
def home():
    return {"message": "WELCOME TO FASTAPI"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="student_db1",
        port=3307
    )

    return connection

@app.get("/db-check")
def check_database():
    try:
        connection = get_db_connection()

        if connection.is_connected():
            connection.close()

            return {
                "status": "success",
                "message": "MySQL connected successfully"
            }

    except mysql.connector.Error as error:
        return {
            "status": "error",
            "message": str(error)
        }


class Student(BaseModel):
    name: str
    email: str
    course: str


@app.post("/students", status_code=201)
def create_student(student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO student (name, email, course)
        VALUES (%s, %s, %s)
    """

    values = (
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query, values)

    connection.commit()

    student_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return {
        "message": "Student created successfully",
        "student_id": student_id
    }

@app.get("/students")
def get_students():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM student"

    cursor.execute(query)

    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "student": students
    }
