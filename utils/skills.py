SKILLS_DB = [
    "python", "java", "c++", "machine learning",
    "deep learning", "nlp", "sql", "flask",
    "django", "html", "css", "javascript",
    "react", "node", "mongodb"
]

def extract_skills(text):
    found_skills = []
    
    for skill in SKILLS_DB:
        if skill in text:
            found_skills.append(skill)
    
    return list(set(found_skills))  # remove duplicates