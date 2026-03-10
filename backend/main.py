"""
ResuMatch — FastAPI Backend Server
Provides API endpoints for resume upload, parsing, and AI matching.
"""

import os
import tempfile
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# File processing
import pdfplumber
from docx import Document

# Internal modules
from resume_parser import parse_resume
from matcher import analyze_match, extract_jd_requirements

app = FastAPI(
    title="ResuMatch API",
    description="AI-Powered Resume & Job Description Matching Engine",
    version="1.0.0",
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Utility Functions ---

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading PDF: {str(e)}")
    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    text = ""
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading DOCX: {str(e)}")
    return text.strip()


def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from uploaded file (PDF or DOCX)."""
    filename = file.filename.lower()

    if not (filename.endswith('.pdf') or filename.endswith('.docx')):
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Please upload a PDF or DOCX file."
        )

    # Save to temp file
    suffix = '.pdf' if filename.endswith('.pdf') else '.docx'
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = file.file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        if filename.endswith('.pdf'):
            text = extract_text_from_pdf(tmp_path)
        else:
            text = extract_text_from_docx(tmp_path)
    finally:
        os.unlink(tmp_path)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from the uploaded file. The file may be empty or image-based."
        )

    return text


# --- API Endpoints ---

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "ResuMatch API",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "POST /api/analyze",
            "parse_resume": "POST /api/parse-resume",
            "health": "GET /api/health",
        }
    }


@app.get("/api/health")
async def health_check():
    """API health check."""
    return {"status": "healthy", "service": "ResuMatch"}


@app.post("/api/parse-resume")
async def parse_resume_endpoint(file: UploadFile = File(...)):
    """Parse a resume file and return extracted information."""
    text = extract_text_from_file(file)
    parsed = parse_resume(text)
    return JSONResponse(content={
        "success": True,
        "data": parsed,
    })


@app.post("/api/analyze")
async def analyze_endpoint(
    resume: UploadFile = File(None),
    resume_text: Optional[str] = Form(None),
    job_description: str = Form(...),
):
    """
    Analyze resume against job description.
    Accepts either a file upload or raw text for the resume.
    """
    # Get resume text
    if resume and resume.filename:
        r_text = extract_text_from_file(resume)
    elif resume_text:
        r_text = resume_text
    else:
        raise HTTPException(
            status_code=400,
            detail="Please provide either a resume file or resume text."
        )

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    # Run the analysis
    try:
        result = analyze_match(r_text, job_description)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis error: {str(e)}"
        )

    return JSONResponse(content={
        "success": True,
        "data": result,
    })


@app.post("/api/analyze-text")
async def analyze_text_endpoint(
    resume_text: str = Form(...),
    job_description: str = Form(...),
):
    """
    Analyze resume text against job description (no file upload).
    """
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text cannot be empty.")
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    try:
        result = analyze_match(resume_text, job_description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")

    return JSONResponse(content={
        "success": True,
        "data": result,
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
