from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any, List

from app.database import get_db
from app.models.models import User, UserProfile, Resume, CareerPrediction, SkillGap, Roadmap, InterviewSession
from app.services.auth import get_current_user, get_admin_user
from app.services.placement_readiness import PlacementReadinessService

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard & Analytics"])

@router.get("/stats")
def get_student_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Aggregates user scores, metrics, weak/strong areas, and readiness breakdown 
    for the primary student dashboard.
    """
    try:
        user_id = current_user.id
        
        # 1. Fetch Latest Entries
        latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).first()
        latest_prediction = db.query(CareerPrediction).filter(CareerPrediction.user_id == user_id).order_by(CareerPrediction.predicted_at.desc()).first()
        latest_skill_gap = db.query(SkillGap).filter(SkillGap.user_id == user_id).order_by(SkillGap.analyzed_at.desc()).first()
        latest_roadmap = db.query(Roadmap).filter(Roadmap.user_id == user_id).order_by(Roadmap.created_at.desc()).first()
        
        # 2. Compute Placement Readiness Score
        readiness_data = PlacementReadinessService.calculate_readiness_score(user_id, db)
        
        # 3. Dynamic Strengths & Weaknesses extraction
        strong_areas = ["Good academic foundation (CGPA)"]
        weak_areas = ["No mock interviews taken yet"]
        
        if latest_resume:
            if latest_resume.suggestions:
                weak = latest_resume.suggestions.get("weak_sections", [])
                strong = latest_resume.suggestions.get("strong_sections", [])
                if weak: weak_areas = weak[:3]
                if strong: strong_areas = strong[:3]
        
        # Add interview performance feedback if available
        interviews = db.query(InterviewSession).filter(InterviewSession.user_id == user_id).all()
        if interviews:
            weak_areas.append("Interview communication structure can be improved.")
            strong_areas.append("Demonstrates technical understanding during coding screenings.")
            if "No mock interviews taken yet" in weak_areas:
                weak_areas.remove("No mock interviews taken yet")

        # 4. Roadmap milestones progress
        roadmap_progress = 0.0
        roadmap_target = "None"
        if latest_roadmap:
            roadmap_progress = latest_roadmap.progress_percent
            roadmap_target = latest_roadmap.target_role

        return {
            "full_name": current_user.full_name,
            "email": current_user.email,
            "cgpa": current_user.cgpa,
            "placement_readiness": readiness_data,
            "resume_score": latest_resume.ats_score if latest_resume else 0,
            "latest_career_prediction": latest_prediction.top_recommendations if latest_prediction else [],
            "skill_gap_readiness": latest_skill_gap.readiness_score if latest_skill_gap else 0,
            "roadmap": {
                "target_role": roadmap_target,
                "progress": roadmap_progress
            },
            "strong_areas": strong_areas,
            "weak_areas": weak_areas,
            "skills_list": latest_resume.parsed_skills if latest_resume else []
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard load failed: {str(e)}")


@router.get("/admin/stats")
def get_admin_dashboard_stats(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Aggregates analytical metrics across all students in the database 
    for the admin panel metrics display.
    """
    try:
        # 1. General User Metrics
        total_students = db.query(User).filter(User.role == "student").count()
        total_resumes = db.query(Resume).count()
        total_interviews = db.query(InterviewSession).count()
        
        # 2. Predicted Careers Distribution (Aggregate Top Recommended Career per Student)
        all_predictions = db.query(CareerPrediction.top_recommendations).all()
        career_distribution = {}
        
        for pred_tuple in all_predictions:
            recs = pred_tuple[0]
            if recs and len(recs) > 0:
                top_role = recs[0].get("role")
                if top_role:
                    career_distribution[top_role] = career_distribution.get(top_role, 0) + 1
                    
        # 3. Most Popular Skills
        all_resumes = db.query(Resume.parsed_skills).all()
        skills_freq = {}
        
        for res_tuple in all_resumes:
            skills = res_tuple[0]
            if skills:
                for skill in skills:
                    skills_freq[skill] = skills_freq.get(skill, 0) + 1
                    
        # Sort skills by popularity
        sorted_skills = sorted(skills_freq.items(), key=lambda x: x[1], reverse=True)
        popular_skills = [{"skill": s, "count": c} for s, c in sorted_skills[:10]]

        # 4. Average CGPA in system
        avg_cgpa = db.query(func.avg(User.cgpa)).filter(User.role == "student").scalar()
        avg_cgpa = round(float(avg_cgpa), 2) if avg_cgpa else 0.0
        
        # 5. Average ATS score in system
        avg_ats = db.query(func.avg(Resume.ats_score)).scalar()
        avg_ats = round(float(avg_ats), 1) if avg_ats else 0.0

        return {
            "total_students": total_students,
            "total_resumes_uploaded": total_resumes,
            "total_mock_interviews": total_interviews,
            "average_cgpa": avg_cgpa,
            "average_ats_score": avg_ats,
            "popular_skills": popular_skills,
            "career_recommendations_distribution": career_distribution
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Admin stats load failed: {str(e)}")
