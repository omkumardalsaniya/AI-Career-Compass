from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.models import User, Resume
from app.schemas.schemas import ResumeResponse
from app.services.auth import get_current_user
from app.services.career_services import ResumeAnalyzerService

router = APIRouter(prefix="/api/resume", tags=["Resume Analyzer"])

@router.post("/analyze", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_and_analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Accepts PDF resume upload, extracts text using PyMuPDF, parses skills using 
    spaCy, runs LLM ATS analysis, and saves evaluation to database.
    """
    # 1. Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported."
        )
        
    try:
        # 2. Read bytes
        file_bytes = await file.read()
        
        # 3. Analyze and Save
        db_resume = ResumeAnalyzerService.analyze_and_save_resume(
            file_bytes=file_bytes,
            file_name=file.filename,
            user_id=current_user.id,
            db=db
        )
        return db_resume
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume analysis failed: {str(e)}"
        )

@router.get("/latest", response_model=ResumeResponse)
def get_latest_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches the candidate's latest analyzed resume."""
    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).order_by(Resume.uploaded_at.desc()).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume analysis found. Please upload a resume first."
        )
    return resume

@router.get("/history", response_model=List[ResumeResponse])
def get_resume_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches a list of all resumes uploaded by the candidate."""
    resumes = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).order_by(Resume.uploaded_at.desc()).all()
    return resumes
