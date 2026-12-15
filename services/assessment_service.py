
from config.database import get_db_connection


def get_student_skills(student_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                sk.skill_id,
                sk.skill_name,
                sk.category,
                ss.current_level
            FROM skills sk
            LEFT JOIN student_skills ss
                ON sk.skill_id = ss.skill_id
                AND ss.student_id = %s
            ORDER BY sk.category, sk.skill_name
        """

        cursor.execute(query, (student_id,))
        return cursor.fetchall()

    except Exception as e:
        print("Skill retrieval error:", e)
        return []

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()



def save_student_assessment(student_id, assessments):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO student_skills
            (student_id, skill_id, current_level)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                current_level = VALUES(current_level)
        """

        values = [
            (student_id, skill_id, level)
            for skill_id, level in assessments
        ]

        print("SAVING STUDENT ID:", student_id)
        print("ASSESSMENT DATA:", values)

        cursor.executemany(query, values)
        connection.commit()

        print("Assessment saved successfully.")

        return True

    except Exception as e:
        if connection is not None:
            connection.rollback()

        print("Assessment saving error:", e)
        return False

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
