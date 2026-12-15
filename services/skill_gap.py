
from config.database import get_db_connection


def analyze_skill_gap(student_id, career_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                s.skill_id,
                s.skill_name,
                cs.required_level,
                ss.current_level,
                ss.student_id AS assessment_student_id

            FROM career_skills cs

            JOIN skills s
                ON cs.skill_id = s.skill_id

            LEFT JOIN student_skills ss
                ON s.skill_id = ss.skill_id
                AND ss.student_id = %s

            WHERE cs.career_id = %s

            ORDER BY cs.required_level DESC
        """

        cursor.execute(query, (student_id, career_id))
        records = cursor.fetchall()

        results = []

        for record in records:

            required = record["required_level"]

            if record["assessment_student_id"] is None:

                current = None
                gap = None
                status = "Not Assessed"

            else:

                current = record["current_level"]
                gap = max(required - current, 0)

                if gap == 0:
                    status = "Requirement Met"

                elif gap >= 3:
                    status = "High Priority"

                else:
                    status = "Needs Improvement"

            results.append({
                "skill_id": record["skill_id"],
                "skill_name": record["skill_name"],
                "current_level": current,
                "required_level": required,
                "gap": gap,
                "status": status
            })

        total_skills = len(results)

        assessed_skills = sum(
            1 for item in results
            if item["status"] != "Not Assessed"
        )

        met_skills = sum(
            1 for item in results
            if item["status"] == "Requirement Met"
        )

        not_assessed = total_skills - assessed_skills

        gap_skills = assessed_skills - met_skills

        summary = {
            "total_skills": total_skills,
            "assessed_skills": assessed_skills,
            "not_assessed": not_assessed,
            "met_skills": met_skills,
            "gap_skills": gap_skills
        }

        return {
            "success": True,
            "skills": results,
            "summary": summary
        }

    except Exception as e:

        print("Skill gap analysis error:", e)

        return {
            "success": False,
            "message": "Unable to analyze skill gaps."
        }

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
