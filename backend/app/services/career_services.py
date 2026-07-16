import logging
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.models import Resume, SkillGap, Roadmap, User, UserProfile
from app.services.pdf_extractor import pdf_extractor_service
from app.services.spacy_matcher import spacy_matcher_service
from app.services.llm_client import llm_client_service

logger = logging.getLogger("career_compass.career_services")

# Standard target skills mapping for Skill Gap Analyzer
TARGET_ROLE_SKILLS = {
    "Machine Learning Engineer": ["Python", "Deep Learning", "PyTorch", "TensorFlow", "Scikit-learn", "Computer Vision", "NLP", "Model Deployment", "Docker", "SQL"],
    "Data Scientist": ["Python", "Statistics", "Pandas", "NumPy", "Scikit-learn", "SQL", "Data Visualization", "Tableau", "Jupyter", "A/B Testing"],
    "Backend Developer": ["Python", "FastAPI", "Django", "SQL", "PostgreSQL", "Redis", "Docker", "REST APIs", "System Design", "Git"],
    "Full Stack Developer": ["JavaScript", "TypeScript", "React", "Node.js", "SQL", "HTML", "CSS", "Tailwind CSS", "REST APIs", "Git"],
    "DevOps Engineer": ["Docker", "Kubernetes", "CI/CD", "AWS", "Linux", "Bash", "Terraform", "Ansible", "Nginx", "Git"],
    "Data Analyst": ["Excel", "Tableau", "SQL", "PowerBI", "Pandas", "NumPy", "Statistics", "Data Cleaning", "Business Intelligence"],
    "Cloud Architect": ["AWS", "Cloud Security", "Terraform", "Docker", "Linux", "Networking", "IAM", "Serverless", "Kubernetes"]
}

class ResumeAnalyzerService:
    @staticmethod
    def analyze_and_save_resume(file_bytes: bytes, file_name: str, user_id: str, db: Session) -> Resume:
        """Processes PDF, extracts skills, conducts LLM analysis, saves to DB and returns record."""
        try:
            # 1. Extract text
            logger.info(f"Extracting text from uploaded PDF: {file_name}")
            text = pdf_extractor_service.extract_text_from_bytes(file_bytes)
            
            # 2. Extract skills using spaCy Matcher
            logger.info("Extracting skills via NLP Matcher...")
            skills = spacy_matcher_service.extract_skills(text)
            
            # 3. Contact Info extraction
            contact_info = spacy_matcher_service.extract_contact_info(text)
            
            # 4. LLM qualitative analysis
            logger.info("Sending resume to LLM for qualitative evaluation...")
            llm_analysis = llm_client_service.analyze_resume(text, skills)
            
            # 5. Populate and Save Model
            # Merge all LLM analysis fields into suggestions JSON field for unified frontend consumption
            # Frontend reads: suggestions.strong_sections, suggestions.weak_sections,
            # suggestions.formatting, suggestions.projects, suggestions.skills
            suggestions_data = {
                "strong_sections": llm_analysis.get("strong_sections", []),
                "weak_sections": llm_analysis.get("weak_sections", []),
                "missing_skills": llm_analysis.get("missing_skills", []),
                **(llm_analysis.get("suggestions", {}))  # Merge nested suggestions dict
            }
            db_resume = Resume(
                user_id=user_id,
                file_name=file_name,
                file_path=f"uploads/{user_id}/{file_name}",
                ats_score=llm_analysis.get("ats_score", 70),
                parsed_skills=skills,
                suggestions=suggestions_data
            )
            
            db.add(db_resume)
            
            # Update user's profile with matching programming languages / skills if possible
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            if profile:
                # Update languages & interests if empty
                langs = [s for s in skills if s in ["Python", "JavaScript", "TypeScript", "C++", "Java", "Go", "Rust", "SQL", "HTML", "CSS", "Bash"]]
                if langs:
                    profile.programming_languages = ",".join(list(set(langs)))
                
            db.commit()
            db.refresh(db_resume)
            logger.info(f"Resume analysis saved successfully for user {user_id} with ATS score: {db_resume.ats_score}")
            return db_resume
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to analyze and save resume: {e}", exc_info=True)
            raise e


class CareerServices:
    @staticmethod
    def analyze_skill_gap(target_role: str, user_id: str, db: Session) -> SkillGap:
        """Compares user's skills with target role expectations and saves result."""
        try:
            # 1. Fetch user's skills from latest resume
            latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).first()
            user_skills = []
            if latest_resume and latest_resume.parsed_skills:
                user_skills = [s.lower() for s in latest_resume.parsed_skills]
                
            # If no resume, check user profile languages
            if not user_skills:
                profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
                if profile and profile.programming_languages:
                    user_skills = [l.lower().strip() for l in profile.programming_languages.split(",") if l.strip()]

            # 2. Get target skills for role
            target_skills = TARGET_ROLE_SKILLS.get(target_role, TARGET_ROLE_SKILLS["Backend Developer"])
            
            # 3. Calculate missing skills and score
            missing_skills = []
            matching_count = 0
            
            for skill in target_skills:
                if skill.lower() in user_skills:
                    matching_count += 1
                else:
                    # Determine learning parameters dynamically
                    difficulty = "Medium"
                    time_est = "2 weeks"
                    priority = "Medium"
                    
                    # High priority/difficulty for core concepts
                    if skill in ["Python", "JavaScript", "SQL", "Docker", "Deep Learning", "System Design"]:
                        difficulty = "High"
                        time_est = "3-4 weeks"
                        priority = "High"
                    elif skill in ["Pandas", "Tableau", "Git", "HTML", "CSS", "Jupyter"]:
                        difficulty = "Low"
                        time_est = "1 week"
                        priority = "Low"
                        
                    missing_skills.append({
                        "skill": skill,
                        "priority": priority,
                        "difficulty": difficulty,
                        "time_estimate": time_est
                    })
            
            # Compute readiness score
            readiness_score = round((matching_count / len(target_skills)) * 100, 2)
            
            # 4. Save to Database
            skill_gap = SkillGap(
                user_id=user_id,
                target_role=target_role,
                missing_skills=missing_skills,
                readiness_score=readiness_score
            )
            db.add(skill_gap)
            db.commit()
            db.refresh(skill_gap)
            
            return skill_gap
        except Exception as e:
            db.rollback()
            logger.error(f"Error conducting skill gap analysis: {e}", exc_info=True)
            raise e

    @staticmethod
    def generate_personalized_roadmap(target_role: str, user_id: str, db: Session) -> Roadmap:
        """Generates a structured learning plan based on current skills and saves to DB."""
        try:
            # 1. Fetch user inputs
            user = db.query(User).filter(User.id == user_id).first()
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).first()
            
            user_skills = latest_resume.parsed_skills if latest_resume else []
            if not user_skills and profile and profile.programming_languages:
                user_skills = [l.strip() for l in profile.programming_languages.split(",") if l.strip()]
                
            user_interests = [i.strip() for i in profile.interests.split(",") if profile and profile.interests]
            
            # 2. Call LLM Service
            logger.info(f"Generating learning roadmap for target role: {target_role}")
            roadmap_steps = llm_client_service.generate_roadmap(target_role, user_skills, user_interests)
            
            # 3. Create database entry
            db_roadmap = Roadmap(
                user_id=user_id,
                target_role=target_role,
                steps=roadmap_steps,
                progress_percent=0.0
            )
            db.add(db_roadmap)
            db.commit()
            db.refresh(db_roadmap)
            
            return db_roadmap
        except Exception as e:
            db.rollback()
            logger.error(f"Error generating personalized roadmap: {e}", exc_info=True)
            raise e
