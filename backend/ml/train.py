import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

def comma_tokenizer(text):
    if not text:
        return []
    return [item.strip() for item in text.split(",") if item.strip()]

def main():
    ml_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(ml_dir, "students_dataset.csv")
    model_path = os.path.join(ml_dir, "career_model.joblib")

    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}. Please run generate_data.py first.")
        return

    print("Loading dataset...")
    df = pd.read_csv(dataset_path)

    # Fill NaN values with empty string
    df = df.fillna("")

    print("Preprocessing features...")

    # Vectorize multi-categorical text features
    skills_vec = CountVectorizer(tokenizer=comma_tokenizer, lowercase=False, token_pattern=None)
    interests_vec = CountVectorizer(tokenizer=comma_tokenizer, lowercase=False, token_pattern=None)
    projects_vec = CountVectorizer(tokenizer=comma_tokenizer, lowercase=False, token_pattern=None)
    languages_vec = CountVectorizer(tokenizer=comma_tokenizer, lowercase=False, token_pattern=None)

    skills_feat = skills_vec.fit_transform(df["skills"]).toarray()
    interests_feat = interests_vec.fit_transform(df["interests"]).toarray()
    projects_feat = projects_vec.fit_transform(df["projects"]).toarray()
    languages_feat = languages_vec.fit_transform(df["programming_languages"]).toarray()

    # Scale numeric feature (CGPA)
    scaler = StandardScaler()
    cgpa_feat = scaler.fit_transform(df[["cgpa"]])

    # Concatenate all features
    X = np.hstack([
        cgpa_feat,
        skills_feat,
        interests_feat,
        projects_feat,
        languages_feat
    ])

    # Encode labels
    le = LabelEncoder()
    y = le.fit_transform(df["target_career"])

    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    print("Training Random Forest Classifier...")
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42)
    rf_model.fit(X_train, y_train)

    # Evaluate model
    y_pred = rf_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {accuracy * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    # Save model and preprocessors
    print(f"Saving model pipeline to {model_path}...")
    model_payload = {
        "model": rf_model,
        "skills_vec": skills_vec,
        "interests_vec": interests_vec,
        "projects_vec": projects_vec,
        "languages_vec": languages_vec,
        "scaler": scaler,
        "label_encoder": le
    }
    
    joblib.dump(model_payload, model_path)
    print("Model training pipeline complete and saved successfully!")

if __name__ == "__main__":
    main()
