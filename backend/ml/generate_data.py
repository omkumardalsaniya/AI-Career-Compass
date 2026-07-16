import csv
import random
import os

# Define target career paths
CAREERS = [
    "Machine Learning Engineer",
    "Data Scientist",
    "Backend Developer",
    "Full Stack Developer",
    "DevOps Engineer",
    "Data Analyst",
    "Cloud Architect"
]

# Define pool of features corresponding to careers to make data realistic but learnable
SKILLS_POOL = {
    "Machine Learning Engineer": ["Deep Learning", "PyTorch", "TensorFlow", "Scikit-Learn", "Computer Vision", "NLP", "Model Deployment", "Neural Networks"],
    "Data Scientist": ["Statistics", "Pandas", "Scikit-Learn", "R Programming", "Data Visualization", "Jupyter", "SQL", "A/B Testing"],
    "Backend Developer": ["FastAPI", "Django", "Node.js", "SQL", "MongoDB", "REST APIs", "Redis", "Docker", "System Design"],
    "Full Stack Developer": ["React", "HTML/CSS", "Javascript", "Node.js", "SQL", "Git", "REST APIs", "Tailwind CSS", "Express.js"],
    "DevOps Engineer": ["Docker", "Kubernetes", "CI/CD", "AWS", "Linux", "Bash Scripting", "Terraform", "Ansible", "Nginx"],
    "Data Analyst": ["Excel", "Tableau", "SQL", "PowerBI", "Pandas", "Data Cleaning", "Business Intelligence", "Statistics"],
    "Cloud Architect": ["AWS", "Azure", "Cloud Security", "Terraform", "Serverless", "Networking", "IAM", "Docker"]
}

INTERESTS_POOL = {
    "Machine Learning Engineer": ["Artificial Intelligence", "Automation", "Math & Algorithms", "Research"],
    "Data Scientist": ["Predictive Modeling", "Business Strategy", "Data Analysis", "Math & Algorithms"],
    "Backend Developer": ["Server Infrastructure", "Database Management", "System Design", "Problem Solving"],
    "Full Stack Developer": ["User Interface Design", "Web Application Development", "Product Building", "Creative Frontend"],
    "DevOps Engineer": ["Automation", "CI/CD Pipelines", "System Administration", "Infrastructure Scale"],
    "Data Analyst": ["Business Intelligence", "Reports & Charts", "Statistical Analysis", "Data Cleaning"],
    "Cloud Architect": ["Cloud Migration", "Distributed Systems", "Infrastructure Scale", "Networking Security"]
}

PROJECTS_POOL = {
    "Machine Learning Engineer": ["Image Classification Model", "Movie Recommendation Engine", "NLP Text Summarizer", "Autonomous Robot Simulation"],
    "Data Scientist": ["Customer Churn Prediction", "Sales Forecasting Pipeline", "Credit Risk Modeling", "Housing Price Regression"],
    "Backend Developer": ["E-commerce REST API Backend", "Redis Caching System", "Distributed Chat Server", "Microservices Middleware"],
    "Full Stack Developer": ["Social Media Dashboard", "Realtime Kanban Board", "Personal Blog App", "SaaS Landing Page & Billing"],
    "DevOps Engineer": ["Automated CI/CD Pipeline Build", "Kubernetes Cluster Auto-scaler", "Terraform Cloud Deployment", "Prometheus Monitoring Dashboard"],
    "Data Analyst": ["Sales Performance Tableau Dashboard", "Marketing Attribution Analysis", "Financial Trend Visualization", "COVID-19 Tracker Dashboard"],
    "Cloud Architect": ["Multi-tier Web App on AWS", "Serverless API Gateway", "Cloud Cost Optimization Plan", "VPC Hybrid Network Design"]
}

LANGUAGES_POOL = {
    "Machine Learning Engineer": ["Python", "C++"],
    "Data Scientist": ["Python", "R", "SQL"],
    "Backend Developer": ["Python", "Go", "SQL", "Javascript"],
    "Full Stack Developer": ["Javascript", "TypeScript", "HTML/CSS", "Python"],
    "DevOps Engineer": ["Bash", "Python", "Go", "YAML"],
    "Data Analyst": ["SQL", "Python", "R"],
    "Cloud Architect": ["Python", "Bash", "JSON/YAML"]
}

def generate_student_profile(career):
    # Select skills, interests, projects, and languages linked to target career
    skills = random.sample(SKILLS_POOL[career], k=random.randint(3, 5))
    interests = random.sample(INTERESTS_POOL[career], k=random.randint(2, 3))
    projects = random.sample(PROJECTS_POOL[career], k=random.randint(1, 2))
    languages = random.sample(LANGUAGES_POOL[career], k=random.randint(1, len(LANGUAGES_POOL[career])))

    # Add 1-2 random noise features from other fields to mimic realistic students
    all_skills = [s for c in CAREERS if c != career for s in SKILLS_POOL[c]]
    skills.extend(random.sample(all_skills, k=random.randint(0, 2)))
    
    all_interests = [i for c in CAREERS if c != career for i in INTERESTS_POOL[c]]
    interests.extend(random.sample(all_interests, k=random.randint(0, 1)))

    all_languages = [l for c in CAREERS if c != career for l in LANGUAGES_POOL[c]]
    languages.extend(random.sample(all_languages, k=random.randint(0, 1)))

    # Unique lists
    skills = list(set(skills))
    interests = list(set(interests))
    projects = list(set(projects))
    languages = list(set(languages))

    # CGPA generation (career-dependent tendencies)
    if career in ["Machine Learning Engineer", "Data Scientist"]:
        cgpa = round(random.uniform(7.8, 9.8), 2)
    elif career in ["Backend Developer", "Cloud Architect"]:
        cgpa = round(random.uniform(7.0, 9.5), 2)
    else:
        cgpa = round(random.uniform(6.5, 9.2), 2)

    # Return structured dict
    return {
        "cgpa": cgpa,
        "skills": ",".join(skills),
        "interests": ",".join(interests),
        "projects": ",".join(projects),
        "programming_languages": ",".join(languages),
        "target_career": career
    }

def main():
    dataset_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(dataset_dir, exist_ok=True)
    dataset_path = os.path.join(dataset_dir, "students_dataset.csv")

    num_samples = 1500
    print(f"Generating {num_samples} student profiles...")

    with open(dataset_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, 
            fieldnames=["cgpa", "skills", "interests", "projects", "programming_languages", "target_career"]
        )
        writer.writeheader()
        
        # Balance dataset across career paths
        for _ in range(num_samples):
            career = random.choice(CAREERS)
            profile = generate_student_profile(career)
            writer.writerow(profile)

    print(f"Dataset successfully saved to: {dataset_path}")

if __name__ == "__main__":
    main()
