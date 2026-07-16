import pytest
from app.models.models import User, UserProfile, Resume, InterviewSession

def get_auth_headers(client, email="testuser@univ.edu", password="securepassword"):
    # 1. Register User
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
        "cgpa": 8.5
    }
    client.post("/api/auth/register", json=payload)

    # 2. Login User
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = client.post("/api/auth/login", json=login_payload)
    token_data = login_response.json()
    return {"Authorization": f"Bearer {token_data['access_token']}"}

def test_career_endpoints(client):
    headers = get_auth_headers(client)

    # Test POST /api/career/predict
    input_data = {
        "skills": ["Python", "Machine Learning", "Scikit-Learn"],
        "interests": ["Data Science", "Artificial Intelligence"],
        "cgpa": 8.5,
        "projects": ["House Price Prediction"],
        "programming_languages": ["Python", "SQL"]
    }
    response = client.post("/api/career/predict", json=input_data, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "top_recommendations" in data
    assert len(data["top_recommendations"]) > 0

    # Test GET /api/career/latest-prediction
    response = client.get("/api/career/latest-prediction", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "top_recommendations" in data

    # Test POST /api/career/skill-gap
    response = client.post("/api/career/skill-gap", json={"target_role": "Data Scientist"}, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "missing_skills" in data
    assert "readiness_score" in data

    # Test GET /api/career/latest-skill-gap
    response = client.get("/api/career/latest-skill-gap", headers=headers)
    assert response.status_code == 200

    # Test POST /api/career/roadmap
    response = client.post("/api/career/roadmap", json={"target_role": "Data Scientist"}, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "steps" in data

    # Test GET /api/career/latest-roadmap
    response = client.get("/api/career/latest-roadmap", headers=headers)
    assert response.status_code == 200


def test_dashboard_endpoints(client, db):
    # Setup test user and get auth headers
    headers = get_auth_headers(client)

    # 1. Fetch Stats - verify default state when no resume or interviews exist
    response = client.get("/api/dashboard/stats", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Test User"
    assert data["resume_score"] == 0
    assert len(data["strong_areas"]) > 0
    assert "No mock interviews taken yet" in data["weak_areas"]

    # 2. Verify admin stats
    # Register a second user (this one will be a "student" since the first registered was "admin")
    student_payload = {
        "email": "student@univ.edu",
        "password": "studentpassword",
        "full_name": "Student User",
        "cgpa": 7.8
    }
    client.post("/api/auth/register", json=student_payload)

    # Note: first registered user is admin, so we can access admin routes
    response = client.get("/api/dashboard/admin/stats", headers=headers)
    assert response.status_code == 200
    admin_data = response.json()
    assert admin_data["total_students"] == 1  # now we have exactly 1 student
    assert "total_resumes_uploaded" in admin_data


def test_chat_query_endpoint(client):
    headers = get_auth_headers(client, email="chatuser@univ.edu")

    # Test chat query route
    query_payload = {"query": "How do I prepare for a data science placement interview?"}
    response = client.post("/api/chat/query", json=query_payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert "answer" in data
    assert "source_documents" in data


def test_mcq_endpoints(client):
    headers = get_auth_headers(client, email="mcquser@univ.edu")

    # 1. Test generate MCQ
    generate_payload = {"topic": "Python"}
    response = client.post("/api/interview/mcq/generate", json=generate_payload, headers=headers)
    assert response.status_code == 200
    gen_data = response.json()
    assert gen_data["topic"] == "Python"
    assert "questions" in gen_data
    assert len(gen_data["questions"]) == 10

    # Get the generated questions
    questions = gen_data["questions"]

    # 2. Test submit MCQ
    answers = []
    for idx, q in enumerate(questions):
        # Answer first 5 correctly, next 3 wrongly, and skip the last 2
        student_answer = q["correct_answer"]
        if idx >= 5 and idx < 8:
            # Pick a wrong answer
            student_answer = "A" if q["correct_answer"] != "A" else "B"
        elif idx >= 8:
            student_answer = "Skip"

        answers.append({
            "question_number": q["question_number"],
            "question": q["question"],
            "options": q["options"],
            "student_answer": student_answer,
            "correct_answer": q["correct_answer"],
            "explanation": q["explanation"],
            "is_correct": False # Backend evaluates this
        })

    submit_payload = {
        "topic": "Python",
        "answers": answers
    }
    submit_response = client.post("/api/interview/mcq/submit", json=submit_payload, headers=headers)
    assert submit_response.status_code == 200
    report_data = submit_response.json()

    assert report_data["topic"] == "Python"
    assert report_data["total_questions"] == 10
    assert report_data["correct_count"] == 5
    assert report_data["wrong_count"] == 3
    assert report_data["skipped_count"] == 2
    assert report_data["total_score"] == 50
    assert report_data["success_percentage"] == 50.0
    assert len(report_data["detailed_review"]) == 10

    # 3. Test that the session is stored in history
    history_response = client.get("/api/interview/history", headers=headers)
    assert history_response.status_code == 200
    history_data = history_response.json()
    mcq_sessions = [s for s in history_data if s["topic"] == "MCQ: Python"]
    assert len(mcq_sessions) == 1
    assert len(mcq_sessions[0]["session_data"]) == 10
