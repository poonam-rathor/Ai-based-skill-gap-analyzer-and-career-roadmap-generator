
from config.database import get_db_connection


def analyze_skill_gap(student_email, career_name):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                st.full_name,
                c.career_name,
                sk.skill_name,
                ss.current_level,
                cs.required_level

            FROM students st

            JOIN careers c
                ON c.career_name = %s

            JOIN career_skills cs
                ON cs.career_id = c.career_id

            JOIN skills sk
                ON sk.skill_id = cs.skill_id

            LEFT JOIN student_skills ss
                ON ss.skill_id = sk.skill_id
                AND ss.student_id = st.student_id

            WHERE st.email = %s
        """

        cursor.execute(query, (career_name, student_email))

        rows = cursor.fetchall()

        if not rows:
            return {
                "error": "Student or career not found."
            }

        skill_details = []

        for row in rows:

            current = row["current_level"]
            required = row["required_level"]

            if current is None:
                gap = None
                status = "Not Assessed"

            else:
                gap = required - current

                if gap >= 3:
                    status = "High Priority"

                elif gap > 0:
                    status = "Needs Improvement"

                elif gap == 0:
                    status = "Requirement Met"

                else:
                    status = "Exceeds Requirement"

            skill_details.append({
                "skill": row["skill_name"],
                "current_level": current,
                "required_level": required,
                "gap": gap,
                "status": status
            })

        total_skills = len(skill_details)

        assessed_skills = [
            skill for skill in skill_details
            if skill["current_level"] is not None
        ]

        summary = {
            "total_skills": total_skills,

            "assessed_skills": len(assessed_skills),

            "not_assessed": (
                total_skills - len(assessed_skills)
            ),

            "met_skills": sum(
                1 for skill in assessed_skills
                if skill["gap"] == 0
            ),

            "gap_skills": sum(
                1 for skill in assessed_skills
                if skill["gap"] > 0
            ),

            "exceeds_skills": sum(
                1 for skill in assessed_skills
                if skill["gap"] < 0
            )
        }

        skill_details.sort(
            key=lambda skill: (
                skill["gap"] is not None,
                skill["gap"] if skill["gap"] is not None else -1
            ),
            reverse=True
        )

        return {
            "summary": summary,
            "details": skill_details
        }

    except Exception as e:

        print("Skill gap analysis error:", e)

        return {
            "error": "Unable to analyze skill gaps."
        }

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
