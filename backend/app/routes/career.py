from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.models import User, CareerPrediction, SkillGap, Roadmap
from app.schemas.schemas import (
    CareerPredictionInput, CareerPredictionResponse,
    SkillGapRequest, SkillGapResponse, RoadmapResponse
)
from app.services.auth import get_current_user
from app.services.career_ml import career_predictor_service
from app.services.career_services import CareerServices

router = APIRouter(prefix="/api/career", tags=["Career Guidance"])

@router.post("/predict", response_model=CareerPredictionResponse)
def predict_career(
    input_data: CareerPredictionInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Uses the trained Random Forest classifier to recommend the top 5 
    career options for a student based on skills, interests, projects, and CGPA.
    """
    try:
        # 1. Run inference (falls back to heuristic rule-based if ML not trained)
        predictions = career_predictor_service.predict(
            skills=input_data.skills,
            interests=input_data.interests,
            cgpa=input_data.cgpa,
            projects=input_data.projects,
            programming_languages=input_data.programming_languages
        )
        
        # 2. Record predictions in the database
        db_prediction = CareerPrediction(
            user_id=current_user.id,
            top_recommendations=predictions
        )
        db.add(db_prediction)
        
        # Also update user profile with latest data
        user = db.query(User).filter(User.id == current_user.id).first()
        if user:
            user.cgpa = input_data.cgpa
            if user.profile:
                user.profile.interests = ",".join(input_data.interests)
                user.profile.programming_languages = ",".join(input_data.programming_languages)
                
        db.commit()
        db.refresh(db_prediction)
        return db_prediction
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Career prediction failed: {str(e)}"
        )

@router.post("/skill-gap", response_model=SkillGapResponse)
def analyze_skill_gap(
    request: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Calculates missing skills and readiness percentage for a specific job role."""
    try:
        skill_gap = CareerServices.analyze_skill_gap(
            target_role=request.target_role,
            user_id=current_user.id,
            db=db
        )
        return skill_gap
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Skill gap analysis failed: {str(e)}"
        )

@router.post("/roadmap", response_model=RoadmapResponse)
def generate_roadmap(
    request: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generates a personalized daily/weekly/monthly study plan for a target role."""
    try:
        roadmap = CareerServices.generate_personalized_roadmap(
            target_role=request.target_role,
            user_id=current_user.id,
            db=db
        )
        return roadmap
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Roadmap generation failed: {str(e)}"
        )

@router.get("/latest-prediction", response_model=CareerPredictionResponse)
def get_latest_prediction(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches the student's most recent career recommendation results."""
    prediction = db.query(CareerPrediction).filter(
        CareerPrediction.user_id == current_user.id
    ).order_by(CareerPrediction.predicted_at.desc()).first()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No career predictions found for this user."
        )
    return prediction

@router.get("/latest-skill-gap", response_model=SkillGapResponse)
def get_latest_skill_gap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches the student's latest skill gap analysis."""
    skill_gap = db.query(SkillGap).filter(
        SkillGap.user_id == current_user.id
    ).order_by(SkillGap.analyzed_at.desc()).first()
    
    if not skill_gap:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No skill gap analysis found for this user."
        )
    return skill_gap

@router.get("/latest-roadmap", response_model=RoadmapResponse)
def get_latest_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches the student's active study roadmap."""
    roadmap = db.query(Roadmap).filter(
        Roadmap.user_id == current_user.id
    ).order_by(Roadmap.created_at.desc()).first()
    
    if not roadmap:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No roadmap found for this user."
        )
    return roadmap
