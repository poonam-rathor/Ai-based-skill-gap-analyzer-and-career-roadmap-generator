
import os

from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for
)
from mysql.connector import Error

from config.database import get_db_connection

from services.auth_service import (
    register_student,
    authenticate_student
)

from services.career_service import get_all_careers

from services.skill_gap_service import analyze_skill_gap

from services.roadmap_service import generate_roadmap

from services.assessment_service import (
    get_student_skills,
    save_student_assessment
)

from services.progress_service import (
    update_skill_progress,
    get_student_progress
)

load_dotenv()


app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from the .env file")


# Homepage
@app.route("/")
def home():

    database_status = "Not connected"

    try:
        connection = get_db_connection()

        if connection.is_connected():
            database_status = "Connected successfully"

        connection.close()

    except Error as e:

        print("Database error:", e)

        database_status = "Connection failed"

    return render_template(
        "index.html",
        database_status=database_status
    )


# Skill gap analysis


# @app.route("/analyze", methods=["GET", "POST"])
# def analyze():
#     if "student_id" not in session:
#      return redirect(url_for("login"))

#     careers = get_all_careers()

#     if request.method == "POST":

#         career_name = request.form.get("career_name", "").strip()

#         if "student_id" not in session:
#            return redirect(url_for("login"))

#         student_email = session["student_email"]

#         # Validate the selected career against database records.
#         valid_careers = {
#             career["career_name"] for career in careers
#         }

#         if career_name not in valid_careers:
#             return render_template(
#                 "analyze.html",
#                 careers=careers,
#                 error="Please select a valid career."
#             )

#         result = analyze_skill_gap(
#             student_email,
#             career_name
#         )

#         if "error" in result:
#             return render_template(
#                 "analyze.html",
#                 careers=careers,
#                 error=result["error"]
#             )

#         return render_template(
#             "results.html",
#             result=result,
#             career_name=career_name
#         )

#     return render_template(
#         "analyze.html",
#         careers=careers
#     )


@app.route("/analyze", methods=["GET", "POST"])
def analyze():

    if "student_id" not in session:
        return redirect(url_for("login"))

    careers = get_all_careers()

    if request.method == "POST":

        career_name = request.form.get("career_name", "").strip()

        student_email = session["student_email"]

        valid_careers = {
            career["career_name"] for career in careers
        }

        if career_name not in valid_careers:
            return render_template(
                "analyze.html",
                careers=careers,
                error="Please select a valid career."
            )

        result = analyze_skill_gap(
            student_email,
            career_name
        )

        if "error" in result:
            return render_template(
                "analyze.html",
                careers=careers,
                error=result["error"]
            )

        return render_template(
            "results.html",
            result=result,
            career_name=career_name
        )

    return render_template(
        "analyze.html",
        careers=careers
    )



@app.route("/roadmap/<career_name>")
def roadmap(career_name):

    if "student_id" not in session:
        return redirect(url_for("login"))

    careers = get_all_careers()

    valid_careers = {
        career["career_name"] for career in careers
    }

    if career_name not in valid_careers:
        return "Invalid career selected.", 404

    student_email = session["student_email"]

    result = generate_roadmap(
        student_email,
        career_name
    )

    if "error" in result:
        return render_template(
            "roadmap.html",
            error=result["error"]
        )

    # Retrieve progress belonging to the logged-in student.
    student_id = session["student_id"]

    progress_records = get_student_progress(student_id)

    # Create a dictionary for quick progress lookup.
    progress_by_skill = {
        item["skill_name"]: item
        for item in progress_records
    }

    # Add saved progress to each roadmap skill.
    for step in result["roadmap"]:

        saved_progress = progress_by_skill.get(step["skill"])

        if saved_progress:
            step["status"] = saved_progress["status"]
            step["progress_percentage"] = (
                saved_progress["progress_percentage"]
            )

        else:
            step["status"] = "Not Started"
            step["progress_percentage"] = 0

    return render_template(
        "roadmap.html",
        result=result
    )


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        education = request.form.get("education", "").strip()

        # Basic server-side validation
        if not all([full_name, email, password, education]):
            return render_template(
                "register.html",
                message="All fields are required."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                message="Password must contain at least 8 characters."
            )

        result = register_student(
            full_name,
            email,
            password,
            education
        )

        return render_template(
            "register.html",
            message=result["message"]
        )

    return render_template("register.html")


# Student Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            return render_template(
                "login.html",
                message="Please enter your email and password."
            )

        student = authenticate_student(email, password)

        if student is None:
            return render_template(
                "login.html",
                message="Invalid email or password."
            )

        # Clear any previous session.
        session.clear()

        # Store only necessary student information.
        session["student_id"] = student["student_id"]
        session["student_email"] = student["email"]
        session["student_name"] = student["full_name"]

        return redirect(url_for("analyze"))

    return render_template("login.html")


# Student Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

@app.route("/assessment", methods=["GET", "POST"])
def assessment():

    # Only logged-in students can access assessments.
    if "student_id" not in session:
        return redirect(url_for("login"))

    student_id = session["student_id"]
    print("CURRENT STUDENT ID:", student_id, flush=True)

    skills = get_student_skills(student_id)

    if request.method == "POST":

        assessments = []

        # Process only skills that exist in the database.
        for skill in skills:

            field_name = f"skill_{skill['skill_id']}"

            selected_level = request.form.get(
                field_name, ""
            ).strip()

            # Blank means the student has not assessed this skill.
            if selected_level == "":
                continue

            try:
                level = int(selected_level)

            except ValueError:
                return render_template(
                    "assessment.html",
                    skills=skills,
                    message="Invalid proficiency level."
                )

            if level < 0 or level > 5:
                return render_template(
                    "assessment.html",
                    skills=skills,
                    message="Levels must be between 0 and 5."
                )

            assessments.append(
                (skill["skill_id"], level)
            )

        if not assessments:
            return render_template(
                "assessment.html",
                skills=skills,
                message="Please assess at least one skill."
            )

        success = save_student_assessment(
            student_id,
            assessments
        )

        if success:
            return redirect(
                url_for("assessment", saved="1")
            )

        return render_template(
            "assessment.html",
            skills=get_student_skills(student_id),
            message="Unable to save assessment."
        )

    message = ""

    if request.args.get("saved") == "1":
        message = "Your assessment was saved successfully!"

    return render_template(
        "assessment.html",
        skills=skills,
        message=message
    )



if __name__ == "__main__":

    app.run(debug=True)
