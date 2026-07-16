from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy.orm.attributes import flag_modified

from app.database import get_db
from app.models.models import User, InterviewSession
from app.schemas.schemas import (
    InterviewStartRequest, InterviewSessionResponse,
    InterviewAnswerRequest, InterviewFeedbackResponse,
    MCQGenerateRequest, MCQGenerateResponse,
    MCQSubmitRequest, MCQReportResponse, MCQAnswerEntry
)
from app.services.auth import get_current_user
from app.services.llm_client import llm_client_service

router = APIRouter(prefix="/api/interview", tags=["AI Interview Coach"])

@router.post("/start", response_model=InterviewSessionResponse)
def start_interview_session(
    request: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generates 5 specialized interview questions on the chosen topic (Python, SQL, ML, etc.) 
    and initializes an interview session in the database.
    """
    try:
        # 1. Generate questions via LLM
        questions = llm_client_service.generate_interview_questions(request.topic)
        
        # 2. Structure initial session data
        session_data = []
        for q in questions:
            session_data.append({
                "question": q,
                "answer": "",
                "score": 0,
                "feedback": "Awaiting candidate response."
            })
            
        # 3. Save to database
        db_session = InterviewSession(
            user_id=current_user.id,
            topic=request.topic,
            session_data=session_data
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        
        return db_session
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start interview session: {str(e)}"
        )

@router.post("/{session_id}/answer", response_model=InterviewFeedbackResponse)
def submit_interview_answer(
    session_id: str,
    answer_data: InterviewAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits an answer to a specific question in the session.
    Evaluates the response using the LLM and updates the session data.
    """
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id,
        InterviewSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found."
        )
        
    # Find matching question in session data
    matched_q_index = -1
    for idx, item in enumerate(session.session_data):
        if item["question"].strip() == answer_data.question.strip():
            matched_q_index = idx
            break
            
    if matched_q_index == -1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The submitted question does not belong to this interview session."
        )
        
    try:
        # Evaluate response via LLM
        evaluation = llm_client_service.evaluate_interview_answer(
            question=answer_data.question,
            answer=answer_data.answer
        )
        
        # Update session data in-place
        updated_data = list(session.session_data)
        updated_data[matched_q_index] = {
            "question": answer_data.question,
            "answer": answer_data.answer,
            "score": evaluation.get("score", 5),
            "feedback": evaluation.get("feedback", ""),
            "model_answer": evaluation.get("model_answer", "")
        }
        session.session_data = updated_data
        
        # Tell SQLAlchemy that the JSON column was modified in-place
        flag_modified(session, "session_data")
        
        db.commit()
        
        return InterviewFeedbackResponse(
            question=answer_data.question,
            answer=answer_data.answer,
            score=evaluation.get("score", 5),
            feedback=evaluation.get("feedback", ""),
            model_answer=evaluation.get("model_answer", "")
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Answer evaluation failed: {str(e)}"
        )

@router.get("/history", response_model=List[InterviewSessionResponse])
def get_interview_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches all past mock interview sessions taken by the student."""
    sessions = db.query(InterviewSession).filter(
        InterviewSession.user_id == current_user.id
    ).order_by(InterviewSession.conducted_at.desc()).all()
    return sessions

@router.get("/{session_id}", response_model=InterviewSessionResponse)
def get_interview_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetches full dialogue, transcript, and scores for a specific interview session."""
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id,
        InterviewSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found."
        )
    return session


@router.post("/mcq/generate", response_model=MCQGenerateResponse)
def generate_mcq(
    request: MCQGenerateRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generates 10 MCQ questions on the chosen topic.
    """
    try:
        questions = llm_client_service.generate_mcq_questions(request.topic)
        return MCQGenerateResponse(topic=request.topic, questions=questions)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate MCQ questions: {str(e)}"
        )


@router.post("/mcq/submit", response_model=MCQReportResponse)
def submit_mcq(
    request: MCQSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits student's answers for MCQ round, evaluates the score,
    persists the session in the database, and returns a detailed report.
    """
    try:
        total_questions = len(request.answers)
        correct_count = 0
        wrong_count = 0
        skipped_count = 0
        
        processed_answers = []
        for ans in request.answers:
            # Check correctness
            student_ans = ans.student_answer.strip().upper()
            correct_ans = ans.correct_answer.strip().upper()
            
            if student_ans == "SKIP":
                is_correct = False
                skipped_count += 1
            elif student_ans == correct_ans:
                is_correct = True
                correct_count += 1
            else:
                is_correct = False
                wrong_count += 1
                
            processed_answers.append({
                "question_number": ans.question_number,
                "question": ans.question,
                "options": {
                    "A": ans.options.A,
                    "B": ans.options.B,
                    "C": ans.options.C,
                    "D": ans.options.D
                },
                "student_answer": ans.student_answer,
                "correct_answer": ans.correct_answer,
                "explanation": ans.explanation,
                "is_correct": is_correct
            })
            
        # Calculate scores
        # Suppose each correct answer is 10 points
        total_score = correct_count * 10
        success_percentage = (correct_count / total_questions) * 100 if total_questions > 0 else 0.0
        
        # Save to database as a special interview session
        # Prefix the topic with 'MCQ: ' to distinguish it
        db_session = InterviewSession(
            user_id=current_user.id,
            topic=f"MCQ: {request.topic}",
            session_data=processed_answers
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        
        return MCQReportResponse(
            topic=request.topic,
            total_score=total_score,
            total_questions=total_questions,
            correct_count=correct_count,
            wrong_count=wrong_count,
            skipped_count=skipped_count,
            success_percentage=success_percentage,
            detailed_review=[MCQAnswerEntry(**ans) for ans in processed_answers]
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit MCQ answers: {str(e)}"
        )
