
from services.progress_service import (
    update_skill_progress,
    get_student_progress
)

student_id = 6
skill_id = 1

# First update: Java progress to 35%
success = update_skill_progress(
    student_id,
    skill_id,
    "In Progress",
    35
)

print("First update:", success)

# Display first saved progress
result = get_student_progress(student_id)

print("\nSAVED PROGRESS:")

for item in result:
    print(
        item["skill_name"],
        "|",
        item["status"],
        "|",
        item["progress_percentage"], "%"
    )

# Second update: Java progress to 70%
success = update_skill_progress(
    student_id,
    skill_id,
    "In Progress",
    70
)

print("\nSecond update:", success)

# Display updated progress
result = get_student_progress(student_id)

print("\nUPDATED PROGRESS:")

for item in result:
    print(
        item["skill_name"],
        "|",
        item["status"],
        "|",
        item["progress_percentage"], "%"
    )
