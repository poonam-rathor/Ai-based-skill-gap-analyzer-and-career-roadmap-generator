
from services.roadmap_service import generate_roadmap

result = generate_roadmap(
    "student1@gmail.com",
    "Java Backend Developer"
)

if "error" in result:
    print("ERROR:", result["error"])

else:
    print("\nCAREER:", result["career"])
    print("TOTAL SKILLS:", result["total_skills_to_improve"])

    print("\nLEARNING SEQUENCE:")

    for step in result["roadmap"]:
        print(
            step["sequence"],
            "-",
            step["skill"],
            "| Gap:", step["gap"],
            "| Priority:", step["priority"]
        )

        print("Resources:")

        for resource in step["resources"]:
            print("  -", resource["name"])
