import os
import sys
import logging
import types
import numpy as np
import joblib

# Setup logging
logger = logging.getLogger("career_compass.ml_service")

# =====================================================================
# SYSTEM PATCH FOR JOBLIB PICKLE RESOLUTION
# Since comma_tokenizer was trained and pickled under backend/ml/train.py,
# we define it here and inject it into the sys.modules to prevent load errors.
# =====================================================================
def comma_tokenizer(text):
    if not text:
        return []
    return [item.strip() for item in text.split(",") if item.strip()]

# Inject into sys.modules to resolve 'ml.train.comma_tokenizer' or '__main__.comma_tokenizer'
try:
    # Handle 'ml.train' import path
    ml_train_module = types.ModuleType("ml.train")
    ml_train_module.comma_tokenizer = comma_tokenizer
    sys.modules["ml.train"] = ml_train_module
    
    # Handle base 'ml' path
    ml_module = types.ModuleType("ml")
    sys.modules["ml"] = ml_module
    
    # Bind to current __main__ if loaded via main script
    import __main__
    __main__.comma_tokenizer = comma_tokenizer
except Exception as e:
    logger.warning(f"Failed to apply joblib import patches: {e}")
# =====================================================================

class CareerPredictorService:
    def __init__(self):
        self.model_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "ml",
            "career_model.joblib"
        )
        self.pipeline = None
        self.load_model()

    def load_model(self):
        """Loads the trained ML model pipeline."""
        if os.path.exists(self.model_path):
            try:
                self.pipeline = joblib.load(self.model_path)
                logger.info("Career Prediction Machine Learning model loaded successfully.")
            except Exception as e:
                logger.error(f"Error loading Career Prediction model: {e}", exc_info=True)
                self.pipeline = None
        else:
            logger.warning(f"Career model not found at {self.model_path}. Using fallback rule-based predictions.")
            self.pipeline = None

    def predict(self, skills: list, interests: list, cgpa: float, projects: list, programming_languages: list) -> list:
        """
        Predicts top 5 careers based on student attributes.
        Falls back to rule-based analysis if the model is not trained/found.
        """
        if self.pipeline:
            try:
                # Format inputs as single comma-separated strings
                skills_str = ",".join(skills)
                interests_str = ",".join(interests)
                projects_str = ",".join(projects)
                languages_str = ",".join(programming_languages)

                # Extract preprocessors
                model = self.pipeline["model"]
                skills_vec = self.pipeline["skills_vec"]
                interests_vec = self.pipeline["interests_vec"]
                projects_vec = self.pipeline["projects_vec"]
                languages_vec = self.pipeline["languages_vec"]
                scaler = self.pipeline["scaler"]
                le = self.pipeline["label_encoder"]

                # Transform features
                skills_feat = skills_vec.transform([skills_str]).toarray()
                interests_feat = interests_vec.transform([interests_str]).toarray()
                projects_feat = projects_vec.transform([projects_str]).toarray()
                languages_feat = languages_vec.transform([languages_str]).toarray()
                cgpa_feat = scaler.transform([[cgpa]])

                # Concatenate features
                X = np.hstack([
                    cgpa_feat,
                    skills_feat,
                    interests_feat,
                    projects_feat,
                    languages_feat
                ])

                # Predict probabilities
                probabilities = model.predict_proba(X)[0]
                classes = le.classes_

                # Sort classes by probability descending
                predictions = []
                for i, prob in enumerate(probabilities):
                    predictions.append({
                        "role": str(classes[i]),
                        "confidence": round(float(prob) * 100, 2)
                    })

                # Sort by confidence descending
                predictions = sorted(predictions, key=lambda x: x["confidence"], reverse=True)
                return predictions[:5]

            except Exception as e:
                logger.error(f"ML Inference failed, using rule-based fallback: {e}", exc_info=True)

        # Fallback Rule-based Heuristic Model
        return self._rule_based_fallback(skills, interests, cgpa, projects, programming_languages)

    def _rule_based_fallback(self, skills: list, interests: list, cgpa: float, projects: list, languages: list) -> list:
        """Deterministic heuristic fallback if model is unavailable."""
        scores = {
            "Machine Learning Engineer": 0,
            "Data Scientist": 0,
            "Backend Developer": 0,
            "Full Stack Developer": 0,
            "DevOps Engineer": 0,
            "Data Analyst": 0,
            "Cloud Architect": 0
        }

        # 1. Skill matches
        skills_lower = [s.lower() for s in skills]
        languages_lower = [l.lower() for l in languages]
        interests_lower = [i.lower() for i in interests]
        projects_lower = [p.lower() for p in projects]

        # ML Engineer
        ml_indicators = ["deep learning", "pytorch", "tensorflow", "scikit-learn", "computer vision", "nlp", "model deployment"]
        scores["Machine Learning Engineer"] += sum(2 for s in skills_lower if s in ml_indicators)
        if "python" in languages_lower: scores["Machine Learning Engineer"] += 2
        if "artificial intelligence" in interests_lower: scores["Machine Learning Engineer"] += 3

        # Data Scientist
        ds_indicators = ["statistics", "pandas", "scikit-learn", "r programming", "data visualization", "jupyter", "math"]
        scores["Data Scientist"] += sum(2 for s in skills_lower if s in ds_indicators)
        if "python" in languages_lower: scores["Data Scientist"] += 1
        if "predictive modeling" in interests_lower: scores["Data Scientist"] += 3

        # Backend Developer
        be_indicators = ["fastapi", "django", "node.js", "sql", "mongodb", "rest apis", "redis", "docker", "system design"]
        scores["Backend Developer"] += sum(2 for s in skills_lower if s in be_indicators)
        if "go" in languages_lower or "python" in languages_lower: scores["Backend Developer"] += 1
        if "database management" in interests_lower: scores["Backend Developer"] += 3

        # Full Stack
        fs_indicators = ["react", "html/css", "javascript", "node.js", "git", "tailwind css", "express.js"]
        scores["Full Stack Developer"] += sum(2 for s in skills_lower if s in fs_indicators)
        if "javascript" in languages_lower or "typescript" in languages_lower: scores["Full Stack Developer"] += 2
        if "user interface design" in interests_lower: scores["Full Stack Developer"] += 3

        # DevOps
        do_indicators = ["docker", "kubernetes", "ci/cd", "aws", "linux", "bash scripting", "terraform", "ansible", "nginx"]
        scores["DevOps Engineer"] += sum(2 for s in skills_lower if s in do_indicators)
        if "bash" in languages_lower: scores["DevOps Engineer"] += 2
        if "automation" in interests_lower: scores["DevOps Engineer"] += 3

        # Data Analyst
        da_indicators = ["excel", "tableau", "sql", "powerbi", "pandas", "data cleaning", "statistics"]
        scores["Data Analyst"] += sum(2 for s in skills_lower if s in da_indicators)
        if "sql" in languages_lower: scores["Data Analyst"] += 2
        if "business intelligence" in interests_lower: scores["Data Analyst"] += 3

        # Cloud Architect
        ca_indicators = ["aws", "azure", "cloud security", "terraform", "serverless", "networking", "iam"]
        scores["Cloud Architect"] += sum(2 for s in skills_lower if s in ca_indicators)
        if "cloud migration" in interests_lower: scores["Cloud Architect"] += 3

        # Normalize scores to pseudo-probabilities
        total_score = sum(scores.values())
        if total_score == 0:
            # Equal uniform distribution if no features match
            return [{"role": role, "confidence": round(100.0 / len(scores), 2)} for role in scores.keys()]

        predictions = []
        for role, score in scores.items():
            conf = round((score / total_score) * 100, 2)
            predictions.append({"role": role, "confidence": conf})

        # Sort descending
        predictions = sorted(predictions, key=lambda x: x["confidence"], reverse=True)
        return predictions[:5]

# Singleton instance
career_predictor_service = CareerPredictorService()
