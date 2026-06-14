
# ResumeMetric AI Engine 🚀

An enterprise-grade Full-Stack Candidate Ingestion & Assessment portal. This application automates the initial layers of talent acquisition by securely parsing PDF resumes, extracting unstructured text, and running data-driven screening algorithms to match candidates against core industry role blueprints.

## 🛠️ Key Architectural Features
- **Asynchronous File Ingestion:** Built on an async FastAPI pipeline to handle multi-part form data streams efficiently.
- **Advanced Phrase Matching:** Utilizes $N$-grams (unigrams, bigrams, trigrams) combined with Fuzzy String Matching thresholds to prevent typos or formatting noise from disrupting candidate evaluations.
- **Recruiter Metrics Dashboard:** Computes a custom quantitative Recruiter Confidence Index alongside explicit skill-gaps matrices and parallel alternative pipeline rankings.

## 💻 Tech Stack
- **Backend:** Python, FastAPI, PyPDF2, RapidFuzz, Clean-Text, Uvicorn
- **Frontend:** React.js, Vite, Axios, Modern Vanilla CSS3

## 🚀 Local Installation & Setup

### Backend Setup
1. Navigate to the backend directory: `cd backend`
2. Create and activate a virtual environment.
3. Install required production packages: `pip install -r requirements.txt`
4. Launch the local development server: `uvicorn main:app --reload`

### Frontend Setup
1. Navigate to the frontend directory: `cd frontend`
2. Install Node dependencies: `npm install`
3. Launch the local interactive UI: `npm run dev`
