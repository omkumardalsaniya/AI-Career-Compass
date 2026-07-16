import pytest


def test_career_ml_service_fallback():
    """Verify career predictor falls back to heuristics gracefully if model path is invalid."""
    from app.services.career_ml import CareerPredictorService

    predictor = CareerPredictorService()
    # Force fallback by nullifying pipeline
    predictor.model_path = "non_existent_file.joblib"
    predictor.pipeline = None

    predictions = predictor.predict(
        skills=["deep learning", "pytorch", "computer vision"],
        interests=["artificial intelligence", "math"],
        cgpa=9.2,
        projects=["Image Classification Model"],
        programming_languages=["python"]
    )

    assert isinstance(predictions, list)
    assert len(predictions) > 0
    # With clear ML signals, Machine Learning Engineer should be top prediction
    assert predictions[0]["role"] == "Machine Learning Engineer"
    assert "confidence" in predictions[0]
    assert isinstance(predictions[0]["confidence"], float)


def test_career_ml_service_returns_valid_structure():
    """Verify inference pipeline returns valid structure (ML model or rule fallback)."""
    from app.services.career_ml import career_predictor_service

    predictions = career_predictor_service.predict(
        skills=["react", "html/css", "javascript"],
        interests=["user interface design"],
        cgpa=8.0,
        projects=["SaaS Landing Page"],
        programming_languages=["javascript", "typescript"]
    )

    assert isinstance(predictions, list)
    assert len(predictions) > 0
    assert len(predictions) <= 5

    # Each prediction must have role and confidence
    for pred in predictions:
        assert "role" in pred
        assert "confidence" in pred
        assert isinstance(pred["confidence"], float)
        assert 0.0 <= pred["confidence"] <= 100.0

    # All returned roles must be valid career types
    valid_roles = {
        "Machine Learning Engineer", "Data Scientist", "Backend Developer",
        "Full Stack Developer", "DevOps Engineer", "Data Analyst", "Cloud Architect"
    }
    for pred in predictions:
        assert pred["role"] in valid_roles
