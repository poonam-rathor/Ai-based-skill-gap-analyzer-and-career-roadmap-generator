
from config.database import get_db_connection
from werkzeug.security import generate_password_hash
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash

def register_student(full_name, email, password, education):

    connection = None
    cursor = None

    try:
        # Convert the original password into a secure hash.
        password_hash = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO students
            (full_name, email, password_hash, education)
            VALUES (%s, %s, %s, %s)
        """

        values = (
            full_name,
            email,
            password_hash,
            education
        )

        cursor.execute(query, values)
        connection.commit()

        return {
            "success": True,
            "message": "Registration successful!"
        }

    except IntegrityError:
        return {
            "success": False,
            "message": "An account with this email already exists."
        }

    except Exception as e:
        print("Registration error:", e)

        return {
            "success": False,
            "message": "Registration failed. Please try again."
        }

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

def authenticate_student(email, password):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                student_id,
                full_name,
                email,
                password_hash,
                education
            FROM students
            WHERE email = %s
        """

        cursor.execute(query, (email,))
        student = cursor.fetchone()

        # Check whether the account exists.
        if student is None:
            return None

        # Verify the entered password against its hash.
        password_is_valid = check_password_hash(
            student["password_hash"],
            password
        )

        if not password_is_valid:
            return None

        # Never send the password hash to the application session.
        student.pop("password_hash")

        return student

    except Exception as e:
        print("Login error:", e)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
