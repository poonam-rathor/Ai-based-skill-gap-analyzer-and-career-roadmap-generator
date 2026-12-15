
RESOURCE_DATABASE = {

    "Java": [
        {
            "name": "Official Java Tutorials",
            "platform": "Dev.java",
            "url": "https://dev.java/learn/",
            "type": "Documentation"
        },
        {
            "name": "Java Programming",
            "platform": "University of Helsinki",
            "url": "https://java-programming.mooc.fi/",
            "type": "Free Course"
        }
    ],

    "REST API": [
        {
            "name": "Postman Learning Center",
            "platform": "Postman",
            "url": "https://learning.postman.com/",
            "type": "Tutorial"
        }
    ],

    "Spring Boot": [
        {
            "name": "Spring Guides",
            "platform": "Spring",
            "url": "https://spring.io/guides",
            "type": "Official Tutorials"
        }
    ],

    "Data Structures": [
        {
            "name": "Data Structures and Algorithms",
            "platform": "GeeksforGeeks",
            "url": "https://www.geeksforgeeks.org/data-structures/",
            "type": "Tutorial"
        }
    ],

    "SQL": [
        {
            "name": "SQLBolt",
            "platform": "SQLBolt",
            "url": "https://sqlbolt.com/",
            "type": "Interactive Course"
        }
    ],

    "DBMS": [
        {
            "name": "DBMS Tutorials",
            "platform": "Neso Academy",
            "url": "https://www.youtube.com/@nesoacademy",
            "type": "Video Lessons"
        }
    ],

    "Communication": [
        {
            "name": "BBC Learning English",
            "platform": "BBC",
            "url": "https://www.bbc.co.uk/learningenglish",
            "type": "Free Lessons"
        }
    ],

    "Problem Solving": [
        {
            "name": "Problem Solving Practice",
            "platform": "HackerRank",
            "url": "https://www.hackerrank.com/domains/algorithms",
            "type": "Practice"
        }
    ]
}


def get_learning_resources(skill_name):

    return RESOURCE_DATABASE.get(skill_name, [])
