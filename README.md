# 🎯 ResuMatch — AI-Powered Resume & Job Description Matching Platform

ResuMatch is a full-stack AI web application that analyzes resumes against job descriptions to calculate compatibility scores, detect skill gaps, and provide actionable improvement suggestions.

## ✨ Features

- **📄 Resume Upload** — Supports PDF and DOCX formats, or paste text directly
- **🧠 AI Resume Parsing** — Extracts name, email, skills, education, experience, certifications, and projects
- **🎯 Smart Matching** — TF-IDF + Cosine Similarity for semantic matching
- **📊 Match Score** — Overall, Skill-based, and Semantic match percentages
- **🔍 Skill Gap Detection** — Identifies missing skills required by the job
- **🤖 ATS Score Simulation** — Weighted ATS compatibility score with breakdown
- **💡 AI Suggestions** — Prioritized improvement recommendations
- **🔑 Keyword Optimization** — Detailed keyword frequency analysis

## 🏗️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, FastAPI, Uvicorn |
| NLP Engine | TF-IDF, Cosine Similarity, Regex NER |
| File Parsing | pdfplumber, python-docx |
| Frontend | React 19, Vite 7 |
| Styling | Vanilla CSS (Dark Glassmorphism) |

## 🚀 Setup & Run

### Prerequisites
- Python 3.9+
- Node.js 18+

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python main.py
```

The API server will start at `http://localhost:8000`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

The frontend will start at `http://localhost:5173`

### 3. Open the App

Navigate to `http://localhost:5173` in your browser.

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/api/health` | API status |
| POST | `/api/parse-resume` | Parse resume file |
| POST | `/api/analyze` | Analyze resume file vs JD |
| POST | `/api/analyze-text` | Analyze resume text vs JD |

## 📂 Project Structure

```
ResuMatch/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── resume_parser.py     # Resume parsing & NER
│   ├── matcher.py           # AI matching engine
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main dashboard component
│   │   ├── App.css          # (unused)
│   │   ├── index.css        # Complete design system
│   │   └── main.jsx         # React entry point
│   ├── index.html           # HTML template
│   └── package.json         # Node dependencies
└── README.md
```

## 📋 License

MIT License — Built as an AI portfolio project.
