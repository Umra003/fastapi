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
        password="YOUR_PASSWORD",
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


@app.get("/students/{student_id}")
def get_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM student WHERE id = %s"

    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student




@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE student
        SET name = %s, email = %s, course = %s
        WHERE id = %s
    """

    values = (
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query, values)

    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student updated successfully"
    }

class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None


@app.patch("/students/{student_id}")
def patch_student(student_id: int, student: StudentUpdate):

    data = student.model_dump(exclude_unset=True)

    if not data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    allowed_fields = {"name", "email", "course"}

    if not set(data).issubset(allowed_fields):
        raise HTTPException(
            status_code=400,
            detail="Invalid fields"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    set_clause = ", ".join(
        [f"{field} = %s" for field in data]
    )

    query = f"UPDATE student SET {set_clause} WHERE id = %s"

    values = tuple(data.values()) + (student_id,)

    cursor.execute(query, values)

    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found or no changes made"
        )

    return {
        "message": "Student details updated successfully"
    }


@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE FROM student WHERE id = %s"

    cursor.execute(query, (student_id,))

    connection.commit()

    deleted_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully"
    }