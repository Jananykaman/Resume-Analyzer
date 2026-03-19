from flask import Flask, render_template, request
import os
import pdfplumber
app = Flask(__name__)
# Upload folder
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
# Skills list
SKILLS = ["python", "java", "sql", "html", "css", "machine learning"]
# Job roles
JOB_ROLES = {
    "python": "Python Developer",
    "html": "Frontend Developer",
    "sql": "Database Developer"
}
# Required skills
REQUIRED_SKILLS = {
    "Python Developer": ["python", "sql", "flask"],
    "Frontend Developer": ["html", "css", "javascript"]
}
def extract_text(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text.lower()
def extract_skills(text):
    return [skill for skill in SKILLS if skill in text]
def calculate_score(skills):
    return min(len(skills) * 15, 100)
def match_jobs(skills):
    jobs = set()
    for skill in skills:
        if skill in JOB_ROLES:
            jobs.add(JOB_ROLES[skill])
    return list(jobs)
def skill_gap(skills, jobs):
    gap = {}
    for job in jobs:
        required = REQUIRED_SKILLS.get(job, [])
        missing = [s for s in required if s not in skills]
        gap[job] = missing
    return gap
def suggestions(skills, gap):
    sug = []
    if len(skills) < 3:
        sug.append("Add more technical skills")
    for job in gap:
        if gap[job]:
            sug.append(f"Learn {', '.join(gap[job])} for {job}")

    sug.append("Add projects section")
    return sug
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        file = request.files["resume"]
        if file:
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(file_path)
            text = extract_text(file_path)
            skills = extract_skills(text)
            score = calculate_score(skills)
            jobs = match_jobs(skills)
            gap = skill_gap(skills, jobs)
            sug = suggestions(skills, gap)
            return render_template("index.html",
                                   skills=skills,
                                   score=score,
                                   jobs=jobs,
                                   gap=gap,
                                   suggestions=sug)
    return render_template("index.html")
if __name__ == "__main__":
    app.run(debug=True)