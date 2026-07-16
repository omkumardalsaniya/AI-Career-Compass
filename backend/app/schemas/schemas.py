from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# ==========================================
# AUTHENTICATION & USER SCHEMAS
# ==========================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters long")
    full_name: str
    cgpa: Optional[float] = Field(None, ge=0.0, le=10.0, description="CGPA must be between 0.0 and 10.0")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    cgpa: Optional[float]
    is_active: bool
    is_verified: bool
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[str] = None
    role: Optional[str] = None

# ==========================================
# PROFILE SCHEMAS
# ==========================================

class UserProfileUpdate(BaseModel):
    interests: Optional[str] = None
    programming_languages: Optional[str] = None
    github_profile: Optional[str] = None
    certifications: Optional[str] = None

class UserProfileResponse(BaseModel):
    id: str
    user_id: str
    interests: Optional[str]
    programming_languages: Optional[str]
    github_profile: Optional[str]
    certifications: Optional[str]
    updated_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# RESUME SCHEMAS
# ==========================================

class ResumeResponse(BaseModel):
    id: str
    user_id: str
    file_name: str
    file_path: str
    ats_score: Optional[float]
    parsed_skills: Optional[List[str]]
    suggestions: Optional[Dict[str, Any]]
    uploaded_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# CAREER PREDICTION SCHEMAS
# ==========================================

class CareerPredictionInput(BaseModel):
    skills: List[str]
    interests: List[str]
    cgpa: float
    projects: List[str]
    programming_languages: List[str]
    personality: Optional[str] = "analytical"

class CareerPredictionResponse(BaseModel):
    id: str
    user_id: str
    top_recommendations: List[Dict[str, Any]]
    predicted_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# SKILL GAP SCHEMAS
# ==========================================

class SkillGapRequest(BaseModel):
    target_role: str

class SkillGapResponse(BaseModel):
    id: str
    user_id: str
    target_role: str
    missing_skills: List[Dict[str, Any]]
    readiness_score: float
    analyzed_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# ROADMAP SCHEMAS
# ==========================================

class RoadmapResponse(BaseModel):
    id: str
    user_id: str
    target_role: str
    steps: List[Dict[str, Any]]
    progress_percent: float
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# INTERVIEW COACH SCHEMAS
# ==========================================

class InterviewStartRequest(BaseModel):
    topic: str  # Python, SQL, ML, Deep Learning, OOP, Behavioral, HR

class InterviewAnswerRequest(BaseModel):
    question: str
    answer: str

class InterviewFeedbackResponse(BaseModel):
    question: str
    answer: str
    score: int  # 1-10
    feedback: str
    model_answer: str

class InterviewSessionResponse(BaseModel):
    id: str
    user_id: str
    topic: str
    session_data: List[Dict[str, Any]]
    conducted_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# MCQ INTERVIEW SCHEMAS
# ==========================================

class MCQOption(BaseModel):
    A: str
    B: str
    C: str
    D: str

class MCQQuestion(BaseModel):
    question_number: int
    question: str
    options: MCQOption
    correct_answer: str   # "A", "B", "C", or "D"
    explanation: str      # Why this answer is correct

class MCQGenerateRequest(BaseModel):
    topic: str

class MCQGenerateResponse(BaseModel):
    topic: str
    questions: List[MCQQuestion]

class MCQAnswerEntry(BaseModel):
    question_number: int
    question: str
    options: MCQOption
    student_answer: str   # "A", "B", "C", "D", or "Skip"
    correct_answer: str
    explanation: str
    is_correct: bool

class MCQSubmitRequest(BaseModel):
    topic: str
    answers: List[MCQAnswerEntry]

class MCQReportResponse(BaseModel):
    topic: str
    total_score: int
    total_questions: int
    correct_count: int
    wrong_count: int
    skipped_count: int
    success_percentage: float
    detailed_review: List[MCQAnswerEntry]


# ==========================================
# RAG CHATBOT SCHEMAS
# ==========================================

class ChatQueryRequest(BaseModel):
    query: str

class ChatQueryResponse(BaseModel):
    query: str
    answer: str
    source_documents: List[str]
