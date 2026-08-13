
from flask import Flask, render_template, request
import pdfplumber
import re

app = Flask(__name__)

# ==============================
# Job Skills Dictionary
# ==============================
JOB_SKILLS = {

    # 💻 TECH ROLES
    "Data Scientist": [
        "python", "machine learning", "deep learning", "nlp",
        "pandas", "numpy", "tensorflow", "statistics", "data analysis"
    ],

    "Software Engineer": [
        "python", "java", "c++", "algorithms", "data structures",
        "oop", "problem solving"
    ],

    "Web Developer": [
        "html", "css", "javascript", "react", "node",
        "frontend", "backend", "api"
    ],

    "Data Analyst": [
        "excel", "sql", "power bi", "tableau",
        "data visualization", "analytics"
    ],

    # 🎨 CREATIVE ROLES
    "Designer": [
        "photoshop", "illustrator", "figma", "ui", "ux",
        "graphic design", "visual design"
    ],

    "Digital Media": [
        "seo", "social media", "marketing",
        "content creation", "branding"
    ],

    # 📊 BUSINESS ROLES
    "HR": [
        "recruitment", "communication", "employee relations",
        "onboarding", "hr policies"
    ],

    "Finance": [
        "accounting", "financial analysis", "budgeting",
        "tax", "excel"
    ],

    "Sales": [
        "sales", "negotiation", "lead generation",
        "client handling", "communication"
    ],

    "Consultant": [
        "analysis", "problem solving", "strategy",
        "business knowledge", "communication"
    ],

    # 🏥 SERVICE ROLES
    "Healthcare": [
        "patient care", "medical", "nursing",
        "clinical", "healthcare"
    ],

    "Fitness Trainer": [
        "fitness", "workout", "training",
        "nutrition", "exercise"
    ],

    # ☎️ SUPPORT ROLES
    "BPO": [
        "communication", "customer service",
        "voice process", "call center"
    ],

    # 👨‍🍳 SPECIALIZED
    "Chef": [
        "cooking", "kitchen", "recipes",
        "food", "cuisine"
    ]
}

# ==============================
# File Validation
# ==============================
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'

# ==============================
# Extract text from PDF
# ==============================
def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    return text

# ==============================
# Clean text
# ==============================
def clean_text(text):
    # Fix spaced characters (P y t h o n → Python)
    text = re.sub(r'(\b\w\b\s)+\b\w\b', lambda x: x.group().replace(" ", ""), text)

    text = text.lower()
    text = re.sub(r'[^a-zA-Z ]', ' ', text)
    text = re.sub(r'\s+', ' ', text)

    return text.strip()

# ==============================
# Extract skills
# ==============================
def extract_skills(text):
    skills_db = set()
    for skills in JOB_SKILLS.values():
        skills_db.update(skills)

    found_skills = []

    for skill in skills_db:
        if skill in text or skill.replace(" ", "") in text:
            found_skills.append(skill)

    return list(set(found_skills))

# ==============================
# Predict roles
# ==============================
def predict_roles(user_skills):
    scores = {}

    for role, skills in JOB_SKILLS.items():
        match = len(set(user_skills) & set(skills))
        scores[role] = match

    sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    top_roles = []
    for role, score in sorted_roles[:3]:
        percentage = int((score / len(JOB_SKILLS[role])) * 100) if JOB_SKILLS[role] else 0
        top_roles.append((role, percentage))

    return top_roles

# ==============================
# Home Route
# ==============================
@app.route("/")
def home():
    return render_template("index.html")

# ==============================
# Analyze Resume
# ==============================
@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files["resume"]

    if not file or file.filename == "":
        return "❌ No file selected"

    if not allowed_file(file.filename):
        return "❌ Only PDF files are allowed"

    try:
        text = extract_text(file)
    except:
        return render_template("index.html", error="❌ Invalid PDF file")

    cleaned = clean_text(text)

    print("===== CLEANED TEXT =====")
    print(cleaned[:500])

    # Extract skills
    skills = extract_skills(cleaned)
    print("Extracted Skills:", skills)

    # Predict roles
    top_roles = predict_roles(skills)

    predicted_role = top_roles[0][0]
    prediction_score = top_roles[0][1]

    # ==============================
    # ATS MATCH LOGIC
    # ==============================
    required_skills = JOB_SKILLS.get(predicted_role, [])

    matched = []
    missing = []

    for req in required_skills:
        found = False
        for skill in skills:
            if req in skill or skill in req:
                found = True
                break
        
        if found:
            matched.append(req)
        else:
            missing.append(req)

    # Score
    if len(required_skills) > 0:
        match_score = int((len(matched) / len(required_skills)) * 100)
    else:
        match_score = 0

    return render_template(
        "result.html",
        prediction=predicted_role,
        prediction_score=prediction_score,
        top_roles=top_roles,
        skills=skills,
        match_score=match_score,
        matched=matched,
        missing=missing
    )

# ==============================
# Run App
# ==============================
if __name__ == "__main__":
    app.run(debug=True)

