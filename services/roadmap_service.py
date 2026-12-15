
from services.skill_gap_service import analyze_skill_gap
from services.resource_service import get_learning_resources
LEARNING_ORDER = {
    "Java": 1,
    "Data Structures": 2,
    "SQL": 3,
    "DBMS": 4,
    "REST API": 5,
    "MySQL": 6,
    "Spring Boot": 7,
    "Communication": 8,
    "Problem Solving": 9,
    "Git": 10
}

def generate_roadmap(student_email, career_name):

    result = analyze_skill_gap(student_email, career_name)

    if "error" in result:
        return result

    roadmap = []

    for skill in result["details"]:

        if skill["gap"] is None or skill["gap"] <= 0:
            continue

        skill_name = skill["skill"]
        current_level = skill["current_level"]
        required_level = skill["required_level"]
        gap = skill["gap"]

        if gap >= 3:
            priority = "High"
        elif gap == 2:
            priority = "Medium"
        else:
            priority = "Low"

        roadmap.append({
            "sequence": LEARNING_ORDER.get(skill_name, 999),
    "skill": skill_name,
    "current_level": current_level,
    "required_level": required_level,
    "gap": gap,
    "priority": priority,
    "status": "Not Started",
    "resources": get_learning_resources(skill_name)
    
})

    roadmap.sort(
    key=lambda item: LEARNING_ORDER.get(
        item["skill"], 999
    )
)

    return {
        "career": career_name,
        "total_skills_to_improve": len(roadmap),
        "roadmap": roadmap
    }
