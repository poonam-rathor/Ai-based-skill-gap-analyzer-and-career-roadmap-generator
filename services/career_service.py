
from config.database import get_db_connection


def get_all_careers():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                career_id,
                career_name,
                description
            FROM careers
            ORDER BY career_name
        """

        cursor.execute(query)

        careers = cursor.fetchall()

        return careers

    except Exception as e:

        print("Career retrieval error:", e)

        return []

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
