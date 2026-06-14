import io
import re
from typing import List, Dict
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import PyPDF2
from rapidfuzz import fuzz, process
from cleantext import clean

app = FastAPI(title="TalentScreener AI Engine")

# Configure CORS so your Vite React frontend (port 5173) can communicate smoothly
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Comprehensive Skill Set Blueprint for the Advanced Fuzzy Matcher
SKILL_SET = [
    "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php", "go", "rust",
    "html", "css", "react", "angular", "vue", "next.js", "node.js", "express", "django", "flask",
    "fastapi", "spring boot", "laravel", "sql", "postgresql", "mysql", "mongodb", "redis", "sqlite",
    "aws", "azure", "gcp", "docker", "kubernetes", "git", "github", "ci/cd", "jenkins", "linux",
    "machine learning", "deep learning", "data science", "nlp", "computer vision", "tensorflow",
    "pytorch", "scikit-learn", "pandas", "numpy", "tableau", "power bi", "excel", "data analysis",
    "spark", "hadoop", "graphql", "rest api", "microservices", "agile", "scrum", "jira"
]

# Industry Role Blueprints to evaluate specific keyword densities
ROLE_BLUEPRINTS = {
    "Backend Developer": ["python", "java", "c++", "node.js", "flask", "django", "sql", "postgresql", "mysql", "mongodb", "rest api", "microservices", "sqlite"],
    "Frontend Developer": ["html", "css", "javascript", "typescript", "react", "angular", "vue", "next.js", "graphql"],
    "Full Stack Developer": ["javascript", "typescript", "html", "css", "react", "node.js", "express", "sql", "mongodb", "rest api", "git", "github"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "azure", "gcp", "git", "github", "ci/cd", "jenkins", "linux"],
    "Data Engineer": ["python", "sql", "postgresql", "mysql", "spark", "hadoop", "mongodb", "redis", "data analysis"],
    "Data Scientist / AI Engineer": ["python", "machine learning", "deep learning", "data science", "nlp", "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy"]
}

# Pydantic Data Schema with your selected features
class ResumeAnalysis(BaseModel):
    primary_role_prediction: str         # Format: "Backend Developer (91%)"
    alternative_roles: List[str]         # Format: ["Full Stack Developer (87%)", "DevOps Engineer (72%)", ...]
    recruiter_confidence_score: int
    skill_gaps: List[str]
    hiring_recommendation: str

def extract_text_from_pdf(pdf_file: bytes) -> str:
    """Extracts raw text strings from uploaded binary PDF data streams safely."""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file))
        text = ""
        
        if len(pdf_reader.pages) == 0:
            raise HTTPException(status_code=400, detail="The uploaded PDF file appears to be empty.")
            
        for i, page in enumerate(pdf_reader.pages):
            try:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
            except Exception:
                continue  # Gracefully skip corrupted pages instead of crashing the pipeline
                
        if not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text layers. PDF might be scanned as flat imagery.")
            
        return text
    except HTTPException as http_err:
        raise http_err
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"PDF Parsing Engine Error: {str(e)}")

def extract_skills(text: str) -> list:
    """Advanced tokenization and fuzzy text processor to map resume contents onto core tech skills."""
    found_skills = set()
    
    cleaned_text = clean(text, fix_unicode=True, to_ascii=True, lower=True, no_line_breaks=False, no_urls=True, no_emails=True)
    words = cleaned_text.split()
    phrases = []
    
    phrases.extend(words)
    for i in range(len(words) - 1):
        phrases.append(f"{words[i]} {words[i+1]}")
    for i in range(len(words) - 2):
        phrases.append(f"{words[i]} {words[i+1]} {words[i+2]}")

    for skill in SKILL_SET:
        if len(skill) <= 3:
            pattern = r"\b" + re.escape(skill) + r"\b" if not re.search(r'\+', skill) else re.escape(skill)
            if re.search(pattern, cleaned_text):
                found_skills.add(skill.title() if skill not in ['css', 'html', 'sql', 'aws', 'api', 'gcp', 'nlp'] else skill.upper())
            continue

        match = process.extractOne(skill, phrases, scorer=fuzz.token_set_ratio)
        if match:
            match_string, match_score, _ = match
            if match_score >= 85:
                found_skills.add(skill.title() if skill not in ['css', 'html', 'sql', 'aws', 'api', 'gcp', 'nlp'] else skill.upper())
                
    return list(found_skills)

def extract_education(text: str) -> List[str]:
    education_keywords = ["bachelor", "master", "phd", "b.tech", "m.tech", "btech", "mtech", "degree", "university", "college"]
    found_edu = []
    for line in text.split('\n'):
        if any(keyword in line.lower() for keyword in education_keywords):
            if len(line.strip()) > 5:
                found_edu.append(line.strip())
    return found_edu

def extract_experience(text: str) -> List[str]:
    exp_keywords = ["experience", "employment", "work history", "project", "intern", "developer at", "engineer at"]
    found_exp = []
    for line in text.split('\n'):
        if any(keyword in line.lower() for keyword in exp_keywords):
            if len(line.strip()) > 8:
                found_exp.append(line.strip())
    return found_exp

def extract_certifications(text: str) -> List[str]:
    cert_keywords = ["certified", "certification", "aws certified", "udemy", "coursera", "nptel", "hackerrank"]
    found_certs = []
    for line in text.split('\n'):
        if any(keyword in line.lower() for keyword in cert_keywords):
            if len(line.strip()) > 5:
                found_certs.append(line.strip())
    return found_certs

def analyze_resume(text: str) -> ResumeAnalysis:
    skills = extract_skills(text) or []
    education = extract_education(text) or []
    experience = extract_experience(text) or []
    certifications = extract_certifications(text) or []
    
    skills_lower = [s.lower() for s in skills]
    
    # Weight and Percentage Calculations for Every Target Role
    role_percentages = {}
    for role_name, blueprint_skills in ROLE_BLUEPRINTS.items():
        matched_skills = sum(1 for bs in blueprint_skills if bs in skills_lower)
        total_blueprint_count = len(blueprint_skills)
        
        match_percentage = int((matched_skills / total_blueprint_count) * 100) if total_blueprint_count > 0 else 0
        
        if match_percentage > 0:
            if experience: match_percentage += 5
            if certifications: match_percentage += 3
            match_percentage = min(match_percentage, 100)
            role_percentages[role_name] = match_percentage
        else:
            if len(skills) > 0:
                role_percentages[role_name] = max(10, int((len(skills) / len(SKILL_SET)) * 40))
            else:
                role_percentages[role_name] = 0

    sorted_roles = sorted(role_percentages.items(), key=lambda x: x[1], reverse=True)
    
    if sorted_roles and sorted_roles[0][1] > 0:
        primary_title, primary_pct = sorted_roles[0]
        primary_role_prediction = f"{primary_title} ({primary_pct}%)"
        
        alternative_roles = []
        for alt_title, alt_pct in sorted_roles[1:]:
            if alt_pct > 0:
                alternative_roles.append(f"{alt_title} ({alt_pct}%)")
    else:
        primary_role_prediction = "General Technical Applicant (25%)"
        alternative_roles = ["Junior QA Specialist (20%)", "Cross-functional Tech Support (15%)"]

    # Calculate Overall Recruiter Confidence Score
    confidence = 25  
    if len(skills) >= 5: confidence += 25
    if len(skills) >= 10: confidence += 10
    if experience: confidence += 20
    if education: confidence += 10
    if certifications: confidence += 10
    confidence = min(confidence, 100)

    # Map Skill Gaps against Primary Predicted Domain
    skill_gaps = []
    matched_role_base = sorted_roles[0][0] if sorted_roles else None
    if matched_role_base in ROLE_BLUEPRINTS:
        target_blueprint = ROLE_BLUEPRINTS[matched_role_base]
        missing_terms = [t.title() if t not in ['css', 'html', 'sql', 'aws', 'api'] else t.upper() for t in target_blueprint if t not in skills_lower]
        if missing_terms:
            skill_gaps.append(f"Missing core keywords standard to {matched_role_base} profiles: {', '.join(missing_terms[:4])}")
            
    if not skill_gaps:
        skill_gaps.append("No critical core technical gaps identified for this role blueprint.")

    # Executive Hiring Recommendation Verdict
    if confidence >= 75:
        hiring_recommendation = "STRONG FIT: Fast-track to technical screening loop immediately. Candidate possesses highly aligned credentials."
    elif confidence >= 50:
        hiring_recommendation = "CONSIDER: Viable candidate. Review specific skill gaps and proceed with an initial recruiter phone screening."
    else:
        hiring_recommendation = "ARCHIVE / LOW ALIGNMENT: Candidate does not meet the minimum density threshold of core domain requirements at this time."

    return ResumeAnalysis(
        primary_role_prediction=primary_role_prediction,
        alternative_roles=alternative_roles,
        recruiter_confidence_score=confidence,
        skill_gaps=skill_gaps,
        hiring_recommendation=hiring_recommendation
    )

@app.post("/api/analyze", response_model=ResumeAnalysis)
async def analyze_endpoint(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Unsupported file format. System strictly accepts PDF structures.")
        
    try:
        contents = await file.read()
        extracted_text = extract_text_from_pdf(contents)
        analysis_payload = analyze_resume(extracted_text)
        return analysis_payload
    except HTTPException as http_err:
        raise http_err
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Processing Failure: {str(e)}")