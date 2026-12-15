
from config.database import get_db_connection


def update_skill_progress(student_id, skill_id, status, percentage):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO student_skill_progress
        (student_id, skill_id, status, progress_percentage)
        VALUES (%s, %s, %s, %s)

        ON DUPLICATE KEY UPDATE
            status = VALUES(status),
            progress_percentage = VALUES(progress_percentage)
    """

    try:
        cursor.execute(
            query,
            (student_id, skill_id, status, percentage)
        )

        connection.commit()
        return True

    except Exception as e:
        connection.rollback()
        print("Progress update error:", e)
        return False

    finally:
        cursor.close()
        connection.close()


def get_student_progress(student_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            s.skill_name,
            p.status,
            p.progress_percentage,
            p.updated_at

        FROM student_skill_progress p

        JOIN skills s
            ON p.skill_id = s.skill_id

        WHERE p.student_id = %s
    """

    try:
        cursor.execute(query, (student_id,))
        return cursor.fetchall()

    except Exception as e:
        print("Progress retrieval error:", e)
        return []

    finally:
        cursor.close()
        connection.close()

