# AI Career Compass 🧭
### *Your Personalized AI-Powered Career Coach & Placement Mentor*

AI Career Compass is a flagship, placement-ready web application built to help final-year engineering students transition smoothly into the tech industry. It uses machine learning to recommend career paths, parses resumes using NLP to compute ATS-friendly scoring, generates step-by-step roadmaps, and simulates mock interviews with instant AI feedback using a local Retrieval-Augmented Generation (RAG) chatbot.

This project is structured around **Clean Layered Architecture** to demonstrate senior-level software engineering, decoupling frameworks, database logic, and AI layers.

---

## 🏗️ System Architecture & Design Patterns

The backend follows a **Clean layered design** inside the FastAPI directory:
- **Presentation Layer (fastapi endpoints)**: Inside `backend/app/routes/`, handling routing parameters and serialized responses.
- **Service Layer (business logic)**: Inside `backend/app/services/`, containing ML prediction algorithms, spaCy parsing logic, RAG vector searches, and performance scoring.
- **Repository / Data Layer (SQLAlchemy ORM)**: Inside `backend/app/database.py` and `backend/app/models/`, abstracting table schema relationships.

```mermaid
graph TD
    User([Student / Admin]) -->|React SPA| FE[Frontend: React + Tailwind + Chart.js]
    FE -->|API Requests + JWT| API[FastAPI Routing Layer]
    
    subgraph FastAPI Backend
        API --> Controllers[Controllers / Route Handlers]
        Controllers --> Services[Business Services]
        
        subgraph Business Services Layer
            Services --> ResumeSvc[Resume Analyzer Service]
            Services --> CareerSvc[Career Predictor Service]
            Services --> SkillSvc[Skill Gap Service]
            Services --> RAGSvc[RAG Chatbot Service]
            Services --> InterviewSvc[Interview Coach Service]
        end
        
        Services --> Repos[Repository Layer: SQLAlchemy]
        Services --> MLModel[ML Pipeline: Scikit-learn]
        Services --> VectorClient[Vector DB: ChromaDB]
    end

    subgraph Data Layer
        Repos --> DB[(PostgreSQL Database / SQLite)]
        VectorClient --> VectorDB[(Vector DB Store)]
    end
```

---

## 🛠️ Tech Stack & Key Core Modules

1. **Frontend**: React (Vite) + TailwindCSS v4 + Lucide Icons + custom glassmorphic variables.
2. **Backend**: FastAPI (Python 3.12) + SQLAlchemy ORM.
3. **Machine Learning Classifier**: Scikit-Learn Random Forest Classifier trained on synthetic B.Tech placement history datasets (`cgpa`, `skills`, `interests`, `projects` as inputs).
4. **Natural Language Parsing**: spaCy (`en_core_web_sm`) token matchers and PyMuPDF PDF stream reader to extract hard technical skills.
5. **RAG Vector Search**: ChromaDB (`PersistentClient`) + local HuggingFace `SentenceTransformers` (`all-MiniLM-L6-v2`) embeddings to query career guides corpus.

---

## 🚀 Setup & Installation Instructions

### Method 1: Local Development Setup (Quickest)

#### 1. Backend Setup
1. Open a terminal and navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python 3.12 virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```
4. Generate the placement dataset and train the ML classifier:
   ```bash
   python ml/generate_data.py
   python ml/train.py
   ```
5. Run the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

#### 2. Frontend Setup
1. In a new terminal, navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install Node packages:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
4. Access the web app at `http://localhost:3000`.

---

### Method 2: Multi-Container Docker Deployment (Production Build)

A production-ready `docker-compose.yml` configures a PostgreSQL database, FastAPI container, and Nginx container:
1. Make sure Docker Desktop is running.
2. Run the compose build in the workspace root:
   ```bash
   docker-compose up --build
   ```
3. Nginx serves the compiled frontend on `http://localhost:3000` and reverse-proxies `/api` routes directly to the backend container.

---

## 🧪 Running the Test Suite

We use `pytest` with an in-memory SQLite database setup. To guarantee test isolation, all connection sessions share a `StaticPool` to prevent schema visibility leaks.
Run the tests:
```bash
venv\Scripts\pytest backend/tests/ -v --tb=short
```

---

## 🎓 Recruiter Interview Preparation Guide
*Here is how to pitch this project to senior interviewers during placements:*

### 1. "Why did you use a hybrid spaCy + LLM model for the Resume Analyzer?"
> *"I designed a hybrid approach to optimize speed, costs, and determinism. A pure LLM parser is slow, prone to hallucination, and expensive at scale. Instead, I used a spaCy token matcher to extract specific hard skills and structures deterministically. I then passed this parsed data to the LLM to write qualitative recommendations and suggestions. This makes the system robust and commercially viable."*

### 2. "How does the career recommender handle predictions?"
> *"I built a Random Forest Classifier trained on synthetic B.Tech placement histories. It processes CGPA, technical skills, interests, and project lists. By transforming categorical elements with multi-label binarization, it evaluates matching probability scores for five entry-level career roles. If the model isn't pre-loaded, it falls back gracefully to a heuristic rule-based recommender to keep the user experience seamless."*

### 3. "How did you configure database testing for FastAPI?"
> *"I set up an isolated test suite using an in-memory SQLite database. To fix the issue where separate test client requests couldn't view tables, I configured SQLAlchemy with a `StaticPool`. This forces all database connections to share the same underlying memory connection during the test lifecycle, ensuring perfect unit testing execution."*
