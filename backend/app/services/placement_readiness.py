import logging
from sqlalchemy.orm import Session
from app.models.models import User, UserProfile, Resume, InterviewSession

logger = logging.getLogger("career_compass.placement_readiness")

class PlacementReadinessService:
    @staticmethod
    def calculate_readiness_score(user_id: str, db: Session) -> dict:
        """
        Calculates a placement readiness score out of 100.
        Weights:
        - CGPA: 15%
        - Resume ATS Score: 20%
        - Skills Count: 15%
        - Projects & GitHub Profile: 15%
        - Certifications: 10%
        - Mock Interview Performance: 25%
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"score": 0, "breakdown": {}}
                
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).first()
            interviews = db.query(InterviewSession).filter(InterviewSession.user_id == user_id).all()
            
            breakdown = {}
            
            # 1. CGPA Component (Max 15 points)
            # Standardizing 0 to 10 scale
            cgpa = user.cgpa if user.cgpa else 6.0
            cgpa_score = min(max((cgpa / 10.0) * 100, 0), 100)
            breakdown["cgpa"] = {
                "value": cgpa,
                "score": round(cgpa_score, 2),
                "contribution": round(cgpa_score * 0.15, 2),
                "weight": 15
            }
            
            # 2. Resume ATS Component (Max 20 points)
            ats_score = latest_resume.ats_score if latest_resume and latest_resume.ats_score else 0
            breakdown["resume"] = {
                "value": f"{ats_score}/100" if latest_resume else "No resume uploaded",
                "score": float(ats_score),
                "contribution": round(float(ats_score) * 0.20, 2),
                "weight": 20
            }
            
            # 3. Skills Component (Max 15 points)
            # Baseline is 8 skills for maximum score
            skills_list = latest_resume.parsed_skills if latest_resume and latest_resume.parsed_skills else []
            if not skills_list and profile and profile.programming_languages:
                skills_list = [s.strip() for s in profile.programming_languages.split(",") if s.strip()]
                
            skills_count = len(skills_list)
            skills_score = min((skills_count / 8.0) * 100, 100)
            breakdown["skills"] = {
                "value": f"{skills_count} skills identified",
                "score": round(skills_score, 2),
                "contribution": round(skills_score * 0.15, 2),
                "weight": 15
            }
            
            # 4. Projects & GitHub Component (Max 15 points)
            # Checking profiles and project details
            has_github = 1 if (profile and profile.github_profile and "github.com" in profile.github_profile.lower()) else 0
            
            # Estimate projects from resume suggestions or profile text
            projects_count = 0
            if latest_resume and latest_resume.suggestions:
                # Mock analysis includes project counting, or we look at word keywords
                projects_count = 2  # default baseline if resume exists
                
            project_score = 50.0  # baseline if user profile exists
            if has_github:
                project_score += 30.0
            if projects_count >= 2:
                project_score += 20.0
                
            project_score = min(project_score, 100.0)
            breakdown["projects"] = {
                "value": f"GitHub linked: {'Yes' if has_github else 'No'}",
                "score": round(project_score, 2),
                "contribution": round(project_score * 0.15, 2),
                "weight": 15
            }
            
            # 5. Certifications Component (Max 10 points)
            certifications_list = []
            if profile and profile.certifications:
                certifications_list = [c.strip() for c in profile.certifications.split(",") if c.strip()]
            cert_count = len(certifications_list)
            cert_score = min((cert_count / 2.0) * 100, 100)  # Max score at 2 certifications
            breakdown["certifications"] = {
                "value": f"{cert_count} certification(s)",
                "score": round(cert_score, 2),
                "contribution": round(cert_score * 0.10, 2),
                "weight": 10
            }
            
            # 6. Interview Performance Component (Max 25 points)
            # Find average score out of 10 from mock interview session evaluations
            total_interview_score = 0
            evaluated_questions_count = 0
            
            for session in interviews:
                if session.session_data:
                    for Q in session.session_data:
                        if "score" in Q:
                            total_interview_score += Q["score"]
                            evaluated_questions_count += 1
            
            if evaluated_questions_count > 0:
                avg_score_out_of_10 = total_interview_score / evaluated_questions_count
                interview_score = (avg_score_out_of_10 / 10.0) * 100
                interview_value = f"{round(avg_score_out_of_10, 1)}/10 average score"
            else:
                # Fallback baseline score if they haven't taken an interview yet
                interview_score = 50.0
                interview_value = "No mock interviews taken yet"
                
            breakdown["interviews"] = {
                "value": interview_value,
                "score": round(interview_score, 2),
                "contribution": round(interview_score * 0.25, 2),
                "weight": 25
            }
            
            # Sum up contributions
            total_readiness_score = sum(comp["contribution"] for comp in breakdown.values())
            
            # Determine placement readiness tier
            tier = "Needs Preparation"
            if total_readiness_score >= 80:
                tier = "Highly Placement Ready"
            elif total_readiness_score >= 60:
                tier = "Moderately Ready"
                
            return {
                "user_id": user_id,
                "overall_score": round(total_readiness_score, 1),
                "tier": tier,
                "breakdown": breakdown
            }
            
        except Exception as e:
            logger.error(f"Failed to calculate placement readiness score: {e}", exc_info=True)
            return {"score": 0, "error": str(e)}
