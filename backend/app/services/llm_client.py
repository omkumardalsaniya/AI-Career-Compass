import os
import json
import logging
import google.generativeai as genai
from app.config import settings

logger = logging.getLogger("career_compass.llm_client")

# Configure Gemini if key is provided and mock is not explicitly forced
if not settings.USE_MOCK_LLM and settings.GEMINI_API_KEY:
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        logger.info("Gemini AI API configured successfully.")
    except Exception as e:
        logger.error(f"Failed to configure Gemini API: {e}. Defaulting to mock mode.")
        settings.USE_MOCK_LLM = True
else:
    logger.info("Starting in MOCK AI mode. No LLM API calls will be made.")
    settings.USE_MOCK_LLM = True


class LLMClientService:
    def _call_gemini_json(self, prompt: str, system_instruction: str = "") -> dict:
        """Helper to invoke Gemini API and return a JSON object."""
        try:
            model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                generation_config={"response_mime_type": "application/json"}
            )
            # Combine system instruction and prompt for model
            full_prompt = f"{system_instruction}\n\nUser Request: {prompt}"
            response = model.generate_content(full_prompt)
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Gemini API JSON Call failed: {e}. Falling back to mock data.", exc_info=True)
            raise e

    def _call_gemini_text(self, prompt: str, system_instruction: str = "") -> str:
        """Helper to invoke Gemini API and return plain text."""
        try:
            model = genai.GenerativeModel(model_name="gemini-1.5-flash")
            full_prompt = f"{system_instruction}\n\nUser Request: {prompt}"
            response = model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini API Text Call failed: {e}.", exc_info=True)
            raise e

    # ==========================================
    # 1. RESUME ANALYZER
    # ==========================================
    def analyze_resume(self, resume_text: str, extracted_skills: list) -> dict:
        """Analyzes resume text and outputs ATS score, strengths, weaknesses, and improvement suggestions."""
        if settings.USE_MOCK_LLM:
            return self._mock_resume_analysis(extracted_skills)
            
        system_instruction = (
            "You are an expert ATS (Applicant Tracking System) parser and technical recruiter. "
            "Analyze the candidate's resume and extract key metrics, strengths, weaknesses, and actionable suggestions. "
            "Return JSON matching this exact structure: "
            '{"ats_score": 75, "strong_sections": ["list", "of", "strengths"], '
            '"weak_sections": ["list", "of", "weaknesses"], '
            '"suggestions": {"formatting": "...", "projects": "...", "skills": "..."}, '
            '"missing_skills": ["Docker", "CI/CD"]}'
        )
        prompt = (
            f"Candidate Skills Extracted by Regex: {extracted_skills}\n\n"
            f"Resume Text:\n{resume_text[:4000]}"  # Truncate text to fit prompt limit safely
        )
        try:
            return self._call_gemini_json(prompt, system_instruction)
        except Exception:
            return self._mock_resume_analysis(extracted_skills)

    # ==========================================
    # 2. ROADMAP GENERATOR
    # ==========================================
    def generate_roadmap(self, target_role: str, user_skills: list, user_interests: list) -> list:
        """Generates a structured monthly, weekly, and daily learning roadmap."""
        if settings.USE_MOCK_LLM:
            return self._mock_roadmap(target_role)

        system_instruction = (
            f"You are a technical career advisor. Design a personalized 3-month roadmap for a student transitioning "
            f"to a '{target_role}' role. Leverage their existing skills and interests. "
            f"Return JSON matching this structure: "
            f'[{"timeframe": "Month 1: Foundation", "weekly_plan": [{"week": "Week 1", "topic": "...", "daily_tasks": ["Day 1: ...", "Day 2: ..."], "milestone": "..."}]}]'
        )
        prompt = (
            f"Target Role: {target_role}\n"
            f"Current Skills: {user_skills}\n"
            f"Interests: {user_interests}"
        )
        try:
            return self._call_gemini_json(prompt, system_instruction)
        except Exception:
            return self._mock_roadmap(target_role)

    # ==========================================
    # 3. INTERVIEW QUESTIONS GENERATOR
    # ==========================================
    def generate_interview_questions(self, topic: str) -> list:
        """Generates a list of 5 structured technical or behavioral interview questions."""
        if settings.USE_MOCK_LLM:
            return self._mock_interview_questions(topic)

        system_instruction = (
            "You are a Senior Engineer conducting technical screening interviews. "
            "Generate 5 distinct interview questions on the topic. Mix basic, intermediate, and advanced scenarios. "
            "Return JSON matching this structure: "
            '{"questions": ["Question 1...", "Question 2..."]}'
        )
        prompt = f"Generate 5 interview questions on the topic: {topic}"
        try:
            res = self._call_gemini_json(prompt, system_instruction)
            return res.get("questions", self._mock_interview_questions(topic))
        except Exception:
            return self._mock_interview_questions(topic)

    # ==========================================
    # 3b. MCQ ASSESSMENT GENERATOR (10 Questions)
    # ==========================================
    def generate_mcq_questions(self, topic: str) -> list:
        """Generates 10 unique MCQ questions with 4 options, correct answer, and technical explanation."""
        if settings.USE_MOCK_LLM:
            return self._mock_mcq_questions(topic)

        system_instruction = (
            "You are an expert AI Technical Interviewer. Generate exactly 10 unique, high-quality Multiple Choice Questions "
            f"strictly on the domain: '{topic}'. Each question must be technical, non-repetitive, and cover different difficulty levels. "
            "Return a JSON array matching this exact structure: "
            '[{"question_number": 1, "question": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, '
            '"correct_answer": "B", "explanation": "B is correct because..."}]'
        )
        prompt = f"Generate 10 unique MCQ questions strictly for the domain: {topic}"
        try:
            result = self._call_gemini_json(prompt, system_instruction)
            if isinstance(result, list) and len(result) >= 5:
                return result
            return self._mock_mcq_questions(topic)
        except Exception:
            return self._mock_mcq_questions(topic)


    # ==========================================
    # 4. INTERVIEW ANSWER EVALUATOR
    # ==========================================
    def evaluate_interview_answer(self, question: str, answer: str) -> dict:
        """Evaluates an interview response and provides a score, critique, and ideal model answer."""
        if settings.USE_MOCK_LLM:
            return self._mock_answer_evaluation(question, answer)

        system_instruction = (
            "You are a Senior Engineer evaluating a candidate's response. "
            "Provide a score out of 10, structured constructive feedback, and an ideal model answer. "
            "Return JSON matching this structure: "
            '{"score": 8, "feedback": "Constructive text...", "model_answer": "Detailed answer..."}'
        )
        prompt = f"Question: {question}\nCandidate Answer: {answer}"
        try:
            return self._call_gemini_json(prompt, system_instruction)
        except Exception:
            return self._mock_answer_evaluation(question, answer)

    # ==========================================
    # 5. RAG CHATBOT CHAT
    # ==========================================
    def chat_with_rag(self, query: str, retrieved_context: str) -> str:
        """Generates answers to student queries using retrieved context from RAG."""
        if settings.USE_MOCK_LLM:
            return self._mock_rag_chat(query)

        system_instruction = (
            "You are 'AI Career Compass Chatbot', an intelligent and friendly career mentor. "
            "Answer the student's question based strictly on the provided Context. "
            "If the answer cannot be derived from the context, use your general knowledge but clearly state that it is general advice. "
            "Be encouraging, highly structured (use bullet points), and concise."
        )
        prompt = f"Context:\n{retrieved_context}\n\nStudent Query: {query}"
        try:
            return self._call_gemini_text(prompt, system_instruction)
        except Exception:
            return self._mock_rag_chat(query)

    # ==========================================
    # MOCK DATA GENERATION FALLBACKS
    # ==========================================
    def _mock_resume_analysis(self, extracted_skills: list) -> dict:
        ats_score = min(max(55 + len(extracted_skills) * 3, 60), 92)
        return {
            "ats_score": ats_score,
            "strong_sections": [
                "Technical Skills section is well-populated.",
                "Education information is clearly presented with CGPA.",
                "Clear project details are included."
            ],
            "weak_sections": [
                "Lack of quantitative metrics (e.g. 'Improved efficiency by X%').",
                "Missing industry-standard DevOps / Cloud tools.",
                "Summary section is generic and does not highlight your core focus."
            ],
            "suggestions": {
                "formatting": "Ensure you use standard margins and avoid double column templates if applying to large companies, as some old ATS parsers read columns incorrectly.",
                "projects": "Modify project descriptions to follow the STAR methodology (Situation, Task, Action, Result). Quantify accomplishments where possible.",
                "skills": f"Based on your current profile containing {', '.join(extracted_skills[:4])}, consider adding cloud computing (AWS) and containerization (Docker) to boost ATS indexability."
            },
            "missing_skills": ["Docker", "Kubernetes", "CI/CD", "AWS", "Unit Testing"]
        }

    def _mock_roadmap(self, target_role: str) -> list:
        return [
            {
                "timeframe": "Month 1: Fundamentals & Core Technologies",
                "weekly_plan": [
                    {
                        "week": "Week 1",
                        "topic": f"Syntax and Core Foundations for {target_role}",
                        "daily_tasks": [
                            "Day 1: Read guide on language foundations.",
                            "Day 2: Write basic scripts and complete 3 coding exercises.",
                            "Day 3: Understand memory structures and data models.",
                            "Day 4: Implement object-oriented structures.",
                            "Day 5: Practice problem solving on arrays & strings."
                        ],
                        "milestone": "Build a command-line prototype implementing core logic."
                    },
                    {
                        "week": "Week 2",
                        "topic": "Frameworks and Advanced Programming Concepts",
                        "daily_tasks": [
                            "Day 1: Setup dev environment with core library frameworks.",
                            "Day 2: Build a basic server/routing setup.",
                            "Day 3: Connect to a local SQLite/PostgreSQL database.",
                            "Day 4: Implement CRUD operations and input validation.",
                            "Day 5: Write unit tests for router endpoints."
                        ],
                        "milestone": "Deploy a running localhost CRUD API."
                    }
                ]
            },
            {
                "timeframe": f"Month 2: Core Engineering & Database Design",
                "weekly_plan": [
                    {
                        "week": "Week 5",
                        "topic": "System Integration and Data Pipelines",
                        "daily_tasks": [
                            "Day 1: Study database index optimization.",
                            "Day 2: Implement relational queries and schemas.",
                            "Day 3: Integrate caching solutions (Redis) for speed.",
                            "Day 4: Add security layers (OAuth2/JWT) to APIs.",
                            "Day 5: Run benchmarks to isolate slow endpoints."
                        ],
                        "milestone": "Secure backend server with functional authentication and fast response times."
                    }
                ]
            }
        ]

    def _mock_interview_questions(self, topic: str) -> list:
        topics_map = {
            "Python": [
                "Explain the difference between list and tuple. When would you use which?",
                "What is GIL (Global Interpreter Lock) in Python and how does it affect multi-threading?",
                "How do decorators work in Python? Write a decorator that logs execution time.",
                "What is the difference between deep copy and shallow copy in Python?",
                "How does memory management work in Python? (Garbage collection, reference counting)"
            ],
            "SQL": [
                "What is the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN?",
                "How do indexes speed up queries? What are the drawbacks of over-indexing?",
                "Explain the ACID properties of a database transaction.",
                "What is database normalization? Explain 1NF, 2NF, and 3NF.",
                "Write a query to find the second highest salary from an Employee table."
            ],
            "Machine Learning": [
                "Explain the bias-variance tradeoff in Machine Learning.",
                "How does a Random Forest classifier work? How does it differ from a Decision Tree?",
                "What is the difference between L1 (Lasso) and L2 (Ridge) regularization?",
                "How do you handle missing values and categorical features in a dataset?",
                "Explain Precision, Recall, and F1-score. When would you prioritize Recall over Precision?"
            ]
        }
        return topics_map.get(topic, [
            "What are your greatest professional strengths and how do they apply to this role?",
            "Tell me about a challenging engineering project you worked on and how you resolved technical obstacles.",
            "Where do you see yourself in 5 years? How does this role align with your goals?",
            "How do you manage team conflicts during university group projects?",
            "Explain a technical concept (like recursion or database joins) to a non-technical person."
        ])

    def _mock_answer_evaluation(self, question: str, answer: str) -> dict:
        if len(answer.strip()) < 15:
            return {
                "score": 3,
                "feedback": "Your response is extremely brief. Try to structure technical answers by stating the definition, explaining the mechanism, and providing a real-world example.",
                "model_answer": "A complete response should define the concepts clearly (e.g. explaining lists as mutable arrays and tuples as immutable structures), contrast their memory foot prints, and explain their use-cases in real systems."
            }
        return {
            "score": 8,
            "feedback": "Great explanation! You covered the core principles and explained the practical tradeoffs. To make this response a 10/10, mention memory allocation overheads or write a quick code snippet.",
            "model_answer": "Excellent response. To stand out, you can articulate that lists are dynamic arrays allocated in blocks with scaling capacity (causing append overheads), whereas tuples are fixed-size structures allocated as single blocks of memory, making them faster to instantiate and read."
        }

    def _mock_rag_chat(self, query: str) -> str:
        query_lower = query.lower()

        if any(k in query_lower for k in ["dsa", "data structure", "algorithm", "leetcode", "coding round"]):
            return (
                "Here is your DSA preparation roadmap:\n\n"
                "* **Phase 1 - Arrays & Strings** (Week 1-2): Master two-pointer, sliding window, prefix sums. Solve 30 problems on LeetCode.\n"
                "* **Phase 2 - Linked Lists & Stacks** (Week 3): Practice reversal, cycle detection, monotonic stacks.\n"
                "* **Phase 3 - Trees & Graphs** (Week 4-5): BFS, DFS, topological sort. These appear in 60% of product company rounds.\n"
                "* **Phase 4 - Dynamic Programming** (Week 6-8): Knapsack, longest subsequences, grid problems.\n"
                "* **Pro Tip**: Solve 150 curated problems over 2 months rather than rushing through 500+ randomly."
            )
        elif any(k in query_lower for k in ["django", "fastapi", "flask", "web framework"]):
            return (
                "Here is what you should consider regarding Python web frameworks:\n\n"
                "* **FastAPI**: Modern, async-native, automatic Swagger docs. Best for REST APIs, ML backends, microservices. Highly favored by recruiters in AI/ML roles.\n"
                "* **Django**: Full-stack, batteries-included. Best for traditional monolithic web apps, admin dashboards, and rapid SaaS prototyping.\n"
                "* **Flask**: Micro-framework, very flexible. Good for small projects and learning, but lacks structure for large apps.\n"
                "* **Recruiter Tip**: For final-year placements, knowing FastAPI + SQLAlchemy demonstrates modern async Python expertise."
            )
        elif any(k in query_lower for k in ["after python", "python next", "next step", "python roadmap"]):
            return (
                "After mastering Python, here is the recommended learning path:\n\n"
                "1. **Data Libraries**: NumPy (arrays) → Pandas (data frames) → Matplotlib (visualization).\n"
                "2. **Machine Learning**: Scikit-learn for supervised/unsupervised models. Then PyTorch for deep learning.\n"
                "3. **Web APIs**: FastAPI to build REST endpoints. Deploy on Render or Railway.\n"
                "4. **Databases**: PostgreSQL + SQLAlchemy ORM. Learn indexing and query optimization.\n"
                "5. **DevOps Basics**: Git, Docker, and basic CI/CD pipelines using GitHub Actions."
            )
        elif any(k in query_lower for k in ["resume", "cv", "ats", "resume tips", "resume format"]):
            return (
                "Resume best practices for placements:\n\n"
                "* **1 Page Rule**: For students with under 2 years experience, keep it to a single page.\n"
                "* **Quantify Impact**: Instead of 'Built a web app', write 'Built a React web app serving 500+ users with 99% uptime'.\n"
                "* **STAR Format for Projects**: Situation → Task → Action → Result for every project bullet.\n"
                "* **ATS Keywords**: Include exact skill names from job descriptions (Python, FastAPI, Docker) — not synonyms.\n"
                "* **GitHub Link**: Always include an active GitHub profile with 2-3 pinned, well-documented repos.\n"
                "* **Avoid**: Tables, photos, columns (some ATS parsers break on multi-column layouts)."
            )
        elif any(k in query_lower for k in ["interview", "technical interview", "hr interview", "interview tips", "crack interview"]):
            return (
                "Interview preparation strategy:\n\n"
                "* **Technical Round**: Focus on DSA (trees, graphs, DP), OOP concepts, and 1 core language (Python/Java/C++).\n"
                "* **System Design** (for senior roles): Understand load balancers, caching (Redis), databases (SQL vs NoSQL).\n"
                "* **HR Round**: Prepare STAR-format stories for 'Tell me about a challenge', 'Teamwork example', 'Failure and learnings'.\n"
                "* **Mock Interviews**: Practice on Pramp.com or with peers. Speaking aloud improves recall by 40%.\n"
                "* **Questions to Ask**: Always ask 'What does the onboarding process look like?' — it signals professionalism."
            )
        elif any(k in query_lower for k in ["machine learning", "ml", "deep learning", "ai", "artificial intelligence", "neural network"]):
            return (
                "AI/ML career guidance:\n\n"
                "* **Entry Point**: Start with Scikit-learn for classical ML — regression, classification, clustering, cross-validation.\n"
                "* **Deep Learning**: PyTorch > TensorFlow for research and modern LLM fine-tuning tasks.\n"
                "* **High Demand Specializations**: Generative AI (RAG, LLM fine-tuning), MLOps (model deployment + monitoring), Computer Vision.\n"
                "* **Must-Have Projects**: Image classifier, sentiment analysis API, and a recommendation system.\n"
                "* **Deployment Stack**: FastAPI + Docker + HuggingFace Spaces (free GPU) or AWS Lambda."
            )
        elif any(k in query_lower for k in ["react", "javascript", "frontend", "node", "typescript", "html", "css"]):
            return (
                "Frontend/Full Stack development guidance:\n\n"
                "* **Must Learn (2025)**: React 18, TypeScript, Tailwind CSS, Next.js (for SSR), and Vite (for fast local dev).\n"
                "* **State Management**: Start with useState/useContext → then Zustand (simpler than Redux for most projects).\n"
                "* **Backend Pair**: Node.js + Express for JS-only stack, or FastAPI for Python + React combination.\n"
                "* **Deployment**: Vercel (Next.js), Netlify (static sites), or Railway (full-stack with DB).\n"
                "* **Portfolio Projects**: Build a real-time chat app, a portfolio site with a blog, and a dashboard with charts."
            )
        elif any(k in query_lower for k in ["sql", "database", "postgresql", "mysql", "mongodb", "nosql"]):
            return (
                "Database skills for placements:\n\n"
                "* **SQL Essentials**: Master JOIN types (INNER, LEFT, FULL OUTER), GROUP BY + HAVING, subqueries, and window functions (ROW_NUMBER, RANK).\n"
                "* **Indexing**: Understand B-tree indexes, when NOT to index (write-heavy tables), and EXPLAIN ANALYZE.\n"
                "* **Interview Queries**: Second highest salary, finding duplicates, department-wise maximum — practice these patterns.\n"
                "* **NoSQL**: MongoDB is good to know for interview diversity. Understand when to use document vs relational models.\n"
                "* **ORMs**: SQLAlchemy (Python), Prisma (Node.js) — interviewers value ORM knowledge for rapid development roles."
            )
        elif any(k in query_lower for k in ["docker", "devops", "kubernetes", "ci/cd", "aws", "cloud", "deployment"]):
            return (
                "DevOps & Cloud learning guide:\n\n"
                "* **Start with Docker**: Understand images, containers, volumes, and docker-compose. This skill alone makes your resume stand out.\n"
                "* **CI/CD**: Set up GitHub Actions for automatic testing + Docker image builds. Very impressive in interviews.\n"
                "* **Cloud Basics**: AWS Free Tier — learn EC2 (VMs), S3 (storage), RDS (managed DB), and Lambda (serverless).\n"
                "* **Kubernetes**: Not required at entry level, but understanding Pods, Deployments, and Services is a bonus.\n"
                "* **For Placements**: Docker + basic AWS knowledge + a deployed project = strong backend candidate profile."
            )
        elif any(k in query_lower for k in ["placement", "job", "salary", "package", "offer", "campus placement", "readiness"]):
            return (
                "Placement strategy for engineering students:\n\n"
                "* **CGPA Cutoff**: Most product companies filter at 7.0+. Service companies (TCS, Infosys) accept 6.0+. Focus on CGPA only if below threshold.\n"
                "* **Timeline**: Start DSA by 5th semester. Apply for internships in 6th semester. Sit for placements in 7th-8th semester.\n"
                "* **Profile Building**: Active GitHub, 1 deployed project, 1 internship or open-source contribution = strong profile.\n"
                "* **High-Package Roles**: ML Engineer, Full Stack (React + Node), and Cloud/DevOps command ₹12-25 LPA at product companies.\n"
                "* **Interview Sequence**: Aptitude → DSA Round → Technical Interview → HR → Offer."
            )
        elif any(k in query_lower for k in ["system design", "architecture", "scalability", "microservices", "load balancer"]):
            return (
                "System Design basics for students:\n\n"
                "* **Client-Server Model**: Understand HTTP request/response cycle, REST vs GraphQL APIs.\n"
                "* **Scalability**: Horizontal scaling (more servers) vs Vertical scaling (bigger server). Load balancers distribute traffic.\n"
                "* **Caching**: Redis stores frequently accessed data in memory, reducing DB load by 90%+.\n"
                "* **Database Sharding**: Splitting a large DB table across multiple servers for performance at scale.\n"
                "* **For Entry-Level Interviews**: Know how to design a URL shortener, a chat app, or a simple Twitter clone. These are classic starter questions."
            )
        elif any(k in query_lower for k in ["git", "github", "version control", "open source", "contribution"]):
            return (
                "Git & GitHub best practices:\n\n"
                "* **Essential Commands**: git clone, git branch, git checkout -b feature/name, git merge, git rebase (for clean history).\n"
                "* **Portfolio Strategy**: Pin 3-5 repos. Each must have a detailed README with: project description, tech stack, setup steps, and screenshots.\n"
                "* **Open Source Contributions**: Find 'good first issue' labels on repos like scikit-learn, FastAPI, or React. Even small doc fixes count.\n"
                "* **GitHub Actions**: Add a CI workflow to auto-run tests on every push. Shows DevOps awareness.\n"
                "* **Recruiter View**: Recruiters check contribution graphs and commit frequency — show consistent activity."
            )
        else:
            return (
                "Based on our career compass knowledge base, here is tailored guidance for you:\n\n"
                "* **Core Engineering**: Write clean, modular code. Follow OOP principles and practice DSA daily.\n"
                "* **Specialization**: Pick one of: AI/ML, Full Stack Development, Backend Engineering, or Cloud/DevOps.\n"
                "* **Project Portfolio**: Build 2-3 projects with real use-cases, deploy them, and document them on GitHub.\n"
                "* **Interview Prep**: Practice DSA on LeetCode (easy→medium), mock interviews on Pramp, and HR questions using STAR format.\n"
                "* **Try asking me more specific questions**: For example, 'How do I learn React?', 'What is the best ML roadmap?', or 'How to write a strong resume?'"
            )

    def _mock_mcq_questions(self, topic: str) -> list:
        """Returns 10 domain-specific MCQs with options, correct answers, and explanations."""
        import random

        banks = {
            "Python": [
                {"question": "What is the output of: `print(type([]) is list)`?", "options": {"A": "False", "B": "True", "C": "None", "D": "TypeError"}, "correct_answer": "B", "explanation": "`type([])` returns `<class 'list'>` and `list is list` evaluates to True. The `is` operator checks identity, and since both refer to the same built-in class object, it returns True."},
                {"question": "Which of the following creates a shallow copy of a list `lst`?", "options": {"A": "lst.copy()", "B": "copy.deepcopy(lst)", "C": "lst", "D": "list(lst.items())"}, "correct_answer": "A", "explanation": "`lst.copy()` creates a shallow copy — a new list object with references to the same elements. `deepcopy` creates a full independent copy. Option C is just another reference to the same list."},
                {"question": "What is the purpose of `__slots__` in a Python class?", "options": {"A": "To restrict attribute creation and save memory", "B": "To enable multiple inheritance", "C": "To make all methods static", "D": "To enforce type hints"}, "correct_answer": "A", "explanation": "`__slots__` prevents the creation of `__dict__` per instance and restricts attributes to only those declared in `__slots__`, significantly reducing memory usage for large numbers of objects."},
                {"question": "What does the `@staticmethod` decorator do?", "options": {"A": "Binds the method to the class, not instance", "B": "Makes the method callable without any implicit first argument", "C": "Caches the method result", "D": "Makes the method private"}, "correct_answer": "B", "explanation": "A `@staticmethod` receives no implicit first argument (neither `self` nor `cls`). It behaves like a regular function but lives in the class namespace for organizational clarity."},
                {"question": "What is a generator in Python?", "options": {"A": "A function that returns a list", "B": "A class that implements __iter__", "C": "A function that uses `yield` to produce values lazily", "D": "A built-in type for creating ranges"}, "correct_answer": "C", "explanation": "A generator is a function that uses `yield` to produce a sequence of values on demand without storing them in memory all at once, making it highly memory-efficient for large datasets."},
                {"question": "Which built-in function returns an iterator of tuples pairing elements from multiple iterables?", "options": {"A": "map()", "B": "zip()", "C": "enumerate()", "D": "filter()"}, "correct_answer": "B", "explanation": "`zip()` combines multiple iterables element-by-element into tuples. For example, `zip([1,2], ['a','b'])` produces `(1,'a'), (2,'b')`."},
                {"question": "What is the GIL (Global Interpreter Lock) in CPython?", "options": {"A": "A lock that prevents multiple native threads from executing Python bytecodes simultaneously", "B": "A garbage collection mechanism", "C": "A module for thread-safe file I/O", "D": "An encryption utility for Python variables"}, "correct_answer": "A", "explanation": "The GIL is a mutex that ensures only one thread executes Python bytecode at a time in CPython, preventing true parallelism for CPU-bound threads but allowing I/O-bound concurrency."},
                {"question": "What is the difference between `is` and `==` in Python?", "options": {"A": "No difference", "B": "`is` checks value equality; `==` checks identity", "C": "`is` checks identity (same object in memory); `==` checks value equality", "D": "`is` works only on strings"}, "correct_answer": "C", "explanation": "`is` compares object identity (same memory address using `id()`), while `==` compares values using `__eq__`. Two separate lists with equal content will pass `==` but fail `is`."},
                {"question": "What does `*args` do in a function definition?", "options": {"A": "Accepts keyword-only arguments", "B": "Accepts a variable number of positional arguments as a tuple", "C": "Unpacks a dictionary into arguments", "D": "Forces all arguments to be passed by reference"}, "correct_answer": "B", "explanation": "`*args` collects any extra positional arguments passed to the function into a tuple, allowing functions to accept a variable number of inputs without defining each explicitly."},
                {"question": "Which data structure does Python's `dict` use internally for O(1) average lookups?", "options": {"A": "Red-Black Tree", "B": "Linked List", "C": "Hash Table", "D": "B-Tree"}, "correct_answer": "C", "explanation": "Python's `dict` is implemented as a hash table. Keys are hashed to compute a bucket index, giving O(1) average-case time complexity for get, set, and delete operations."},
            ],
            "SQL": [
                {"question": "Which SQL clause is used to filter groups after aggregation?", "options": {"A": "WHERE", "B": "HAVING", "C": "GROUP BY", "D": "FILTER"}, "correct_answer": "B", "explanation": "`HAVING` filters rows after `GROUP BY` aggregation. `WHERE` filters rows before aggregation. Example: `SELECT dept, COUNT(*) FROM employees GROUP BY dept HAVING COUNT(*) > 5`."},
                {"question": "What is the difference between INNER JOIN and LEFT JOIN?", "options": {"A": "INNER JOIN returns all rows from the left table; LEFT JOIN returns matching rows only", "B": "INNER JOIN returns only matching rows; LEFT JOIN returns all rows from left table plus matched rows from right", "C": "They are identical", "D": "LEFT JOIN always returns fewer rows"}, "correct_answer": "B", "explanation": "INNER JOIN returns only rows where the join condition matches in BOTH tables. LEFT JOIN returns ALL rows from the left table; rows with no match in the right table get NULL values for right-table columns."},
                {"question": "What does a database INDEX do?", "options": {"A": "Creates a backup of the table", "B": "Speeds up SELECT queries by creating a separate data structure for faster lookups", "C": "Prevents duplicate rows", "D": "Encrypts column values"}, "correct_answer": "B", "explanation": "An index (typically a B-tree or hash structure) allows the database engine to find rows matching a WHERE clause without scanning the entire table, reducing query time from O(n) to O(log n)."},
                {"question": "What is a PRIMARY KEY constraint?", "options": {"A": "A column that can contain NULL values", "B": "A column or combination that uniquely identifies each row and cannot be NULL", "C": "A foreign key reference to another table", "D": "An automatically incremented column"}, "correct_answer": "B", "explanation": "A PRIMARY KEY uniquely identifies each record in a table. It implicitly enforces NOT NULL and UNIQUE constraints. A table can have only one primary key but it can span multiple columns (composite key)."},
                {"question": "What is the SQL window function `ROW_NUMBER()` used for?", "options": {"A": "Counts total rows in a table", "B": "Assigns a sequential integer to each row within a partition ordered by specified columns", "C": "Returns the first row of each group", "D": "Removes duplicate rows"}, "correct_answer": "B", "explanation": "`ROW_NUMBER() OVER (PARTITION BY col ORDER BY col2)` assigns a unique sequential number to rows within each partition. Useful for pagination and finding top-N records per group."},
                {"question": "Which normal form eliminates transitive dependencies?", "options": {"A": "1NF", "B": "2NF", "C": "3NF", "D": "BCNF"}, "correct_answer": "C", "explanation": "Third Normal Form (3NF) eliminates transitive dependencies, meaning non-key attributes must not depend on other non-key attributes. 2NF eliminates partial dependencies on a composite key."},
                {"question": "What does `EXPLAIN` or `EXPLAIN ANALYZE` do in SQL?", "options": {"A": "Shows the SQL syntax errors", "B": "Displays the query execution plan including estimated cost and actual rows scanned", "C": "Runs the query in dry-run mode", "D": "Shows table column definitions"}, "correct_answer": "B", "explanation": "`EXPLAIN` shows the query plan (index scans, sequential scans, joins) the optimizer chose. `EXPLAIN ANALYZE` actually executes the query and shows real runtime statistics, helping identify slow operations."},
                {"question": "What is a FOREIGN KEY?", "options": {"A": "A key used for encryption", "B": "A column that must match a PRIMARY KEY value in another table, enforcing referential integrity", "C": "A unique index on a column", "D": "A computed column"}, "correct_answer": "B", "explanation": "A FOREIGN KEY creates a referential integrity constraint between two tables. The value in the FK column must either exist in the referenced PRIMARY KEY column or be NULL (if nullable)."},
                {"question": "What is the result of a FULL OUTER JOIN?", "options": {"A": "Only matching rows from both tables", "B": "All rows from the left table with NULLs for unmatched right rows", "C": "All rows from both tables; NULLs where there is no match on either side", "D": "The Cartesian product of both tables"}, "correct_answer": "C", "explanation": "FULL OUTER JOIN returns all rows from both the left and right tables. Where there is no match, NULL fills the columns from the unmatched table. It is the union of LEFT JOIN and RIGHT JOIN."},
                {"question": "Write the query to find the second highest salary from an Employee table.", "options": {"A": "SELECT MAX(salary) FROM Employee WHERE salary < MAX(salary)", "B": "SELECT salary FROM Employee ORDER BY salary DESC LIMIT 1 OFFSET 1", "C": "SELECT TOP 2 salary FROM Employee", "D": "SELECT SECOND(salary) FROM Employee"}, "correct_answer": "B", "explanation": "`ORDER BY salary DESC LIMIT 1 OFFSET 1` skips the highest salary (offset 1) and returns the next one. Alternatively, `SELECT MAX(salary) FROM Employee WHERE salary < (SELECT MAX(salary) FROM Employee)` also works."},
            ],
            "Machine Learning": [
                {"question": "What is the bias-variance tradeoff?", "options": {"A": "High bias = overfitting; High variance = underfitting", "B": "High bias = underfitting (oversimplified model); High variance = overfitting (too sensitive to training data)", "C": "Bias and variance are unrelated concepts", "D": "Both high bias and high variance cause underfitting"}, "correct_answer": "B", "explanation": "Bias is the error from incorrect assumptions in the model (underfitting). Variance is sensitivity to fluctuations in training data (overfitting). Good models balance both. Regularization helps reduce variance while ensemble methods reduce bias."},
                {"question": "What is the purpose of Cross-Validation?", "options": {"A": "To speed up training", "B": "To validate the model on production data", "C": "To estimate model generalization performance by training/testing on different data splits", "D": "To reduce the number of features"}, "correct_answer": "C", "explanation": "K-Fold Cross-Validation splits the data into k subsets, training on k-1 folds and testing on the remaining fold, repeating k times. This provides a reliable estimate of how the model will perform on unseen data."},
                {"question": "How does Random Forest reduce overfitting compared to a single Decision Tree?", "options": {"A": "By pruning every tree aggressively", "B": "By training on the full dataset each time", "C": "By averaging predictions of many trees trained on random data subsets with random feature selection", "D": "By increasing the max depth of each tree"}, "correct_answer": "C", "explanation": "Random Forest uses bagging (bootstrap aggregating) — training multiple trees on random data samples with random feature subsets. Averaging reduces variance, since individual trees overfit to different noise patterns that cancel out in aggregation."},
                {"question": "What is the difference between L1 and L2 regularization?", "options": {"A": "L1 adds squared penalty; L2 adds absolute value penalty", "B": "L1 (Lasso) adds absolute value penalty and can zero out coefficients; L2 (Ridge) adds squared penalty and shrinks coefficients", "C": "L1 and L2 are identical", "D": "L1 is for classification; L2 is for regression"}, "correct_answer": "B", "explanation": "L1 (Lasso) regularization adds the sum of absolute values of coefficients to the loss, driving some to exactly zero (feature selection). L2 (Ridge) adds squared values, shrinking all coefficients but rarely zeroing them."},
                {"question": "What does the F1-Score measure?", "options": {"A": "The accuracy of predictions", "B": "The harmonic mean of Precision and Recall", "C": "The area under the ROC curve", "D": "The ratio of true negatives to all negatives"}, "correct_answer": "B", "explanation": "F1-Score = 2 × (Precision × Recall) / (Precision + Recall). It is used when classes are imbalanced and you need to balance false positives (Precision) and false negatives (Recall)."},
                {"question": "What is gradient descent?", "options": {"A": "An algorithm to find the maximum of a loss function", "B": "An optimization algorithm that iteratively updates model parameters in the direction of the steepest descent of the loss function", "C": "A regularization technique", "D": "A data preprocessing method"}, "correct_answer": "B", "explanation": "Gradient descent computes the gradient (partial derivatives) of the loss with respect to each parameter and updates parameters by subtracting `learning_rate × gradient`. This iteratively minimizes the loss function."},
                {"question": "What is the vanishing gradient problem?", "options": {"A": "When loss becomes zero too quickly", "B": "When gradients become extremely small as they propagate backward through many layers, making early layers learn very slowly", "C": "When batch size is too large", "D": "When the learning rate is too high"}, "correct_answer": "B", "explanation": "In deep networks, gradients are multiplied through each layer during backpropagation. With saturating activations like sigmoid, gradients shrink exponentially, effectively stopping early layers from learning. ReLU and batch normalization help mitigate this."},
                {"question": "What is the role of a kernel in an SVM (Support Vector Machine)?", "options": {"A": "To initialize weights", "B": "To split data into train/test sets", "C": "To transform data into a higher-dimensional space where a linear separator can be found", "D": "To prune support vectors"}, "correct_answer": "C", "explanation": "Kernel functions (RBF, polynomial, linear) compute dot products in a transformed feature space without explicitly computing the transformation (kernel trick). This allows SVMs to find non-linear decision boundaries efficiently."},
                {"question": "What does PCA (Principal Component Analysis) do?", "options": {"A": "Classifies data into clusters", "B": "Reduces dimensionality by projecting data onto directions of maximum variance", "C": "Normalizes features to unit scale", "D": "Removes correlated features by deletion"}, "correct_answer": "B", "explanation": "PCA finds the eigenvectors of the covariance matrix (principal components) and projects data onto the top k components that explain the most variance. This reduces dimensions while preserving maximum information."},
                {"question": "What is the difference between a parametric and non-parametric ML model?", "options": {"A": "Parametric models have no hyperparameters", "B": "Parametric models have a fixed number of parameters regardless of training size; non-parametric models grow with data", "C": "Non-parametric models require more labeled data", "D": "They are the same thing"}, "correct_answer": "B", "explanation": "Parametric models (linear regression, logistic regression, neural networks) have a fixed parameter count defined by architecture. Non-parametric models (KNN, Decision Trees, SVMs with large datasets) grow in complexity with more training data."},
            ],
            "DSA": [
                {"question": "What is the time complexity of searching in a balanced Binary Search Tree (BST)?", "options": {"A": "O(1)", "B": "O(n)", "C": "O(log n)", "D": "O(n log n)"}, "correct_answer": "C", "explanation": "A balanced BST (like AVL or Red-Black Tree) has height O(log n). Each comparison halves the search space, giving O(log n) average and worst-case search time."},
                {"question": "Which sorting algorithm has the best average-case time complexity?", "options": {"A": "Bubble Sort – O(n²)", "B": "Merge Sort – O(n log n)", "C": "Insertion Sort – O(n²)", "D": "Selection Sort – O(n²)"}, "correct_answer": "B", "explanation": "Merge Sort divides the array in half recursively (O(log n) levels) and merges each level in O(n) time, giving O(n log n) overall. It is stable and consistent unlike QuickSort which degrades to O(n²) in worst case."},
                {"question": "What data structure does BFS (Breadth-First Search) use internally?", "options": {"A": "Stack", "B": "Priority Queue", "C": "Queue", "D": "Heap"}, "correct_answer": "C", "explanation": "BFS uses a Queue (FIFO) to explore nodes level by level. When a node is visited, its unvisited neighbors are added to the back of the queue and processed in order."},
                {"question": "What is a hash collision and how is it handled?", "options": {"A": "When two keys map to the same hash bucket; handled by chaining (linked list) or open addressing (probing)", "B": "When a hash table runs out of memory", "C": "When two hash tables are merged", "D": "When a key is not found in the table"}, "correct_answer": "A", "explanation": "A collision occurs when two different keys produce the same hash value. Chaining stores multiple elements in a linked list at each bucket. Open addressing probes for the next available slot (linear, quadratic, or double hashing)."},
                {"question": "What is dynamic programming?", "options": {"A": "Programming with dynamic typing", "B": "Writing code that adapts at runtime", "C": "An optimization technique that solves problems by breaking them into overlapping subproblems and storing results to avoid recomputation", "D": "A sorting technique"}, "correct_answer": "C", "explanation": "DP solves complex problems by breaking them into simpler overlapping subproblems and caching (memoization) or building up results bottom-up (tabulation). Classic examples: Fibonacci, 0/1 Knapsack, Longest Common Subsequence."},
                {"question": "What is the space complexity of DFS on a graph with V vertices and E edges?", "options": {"A": "O(1)", "B": "O(V)", "C": "O(E)", "D": "O(V + E)"}, "correct_answer": "B", "explanation": "DFS uses a stack (implicit recursion or explicit). In the worst case (a line graph), the recursion depth is O(V). The visited array is O(V). Total space is O(V)."},
                {"question": "Which data structure is ideal for implementing a `getMin()` in O(1) time?", "options": {"A": "Regular Stack", "B": "Queue", "C": "Min Stack (stack with auxiliary min-tracking)", "D": "Heap"}, "correct_answer": "C", "explanation": "A Min Stack maintains a secondary stack that tracks the minimum at each level. On push, compare with the top of the min-stack and push the smaller value. On pop, also pop from the min-stack. Both operations are O(1)."},
                {"question": "What is the time complexity of inserting into a Max-Heap?", "options": {"A": "O(1)", "B": "O(log n)", "C": "O(n)", "D": "O(n log n)"}, "correct_answer": "B", "explanation": "After inserting at the end of the heap array, the element bubbles up to restore the heap property (heapify-up). Each step moves one level up in a tree of height O(log n), so insertion is O(log n)."},
                {"question": "What is the sliding window technique used for?", "options": {"A": "Sorting arrays in place", "B": "Graph traversal optimization", "C": "Efficiently solving problems on contiguous subarrays or substrings by maintaining a window that slides across the input", "D": "Dynamic programming on trees"}, "correct_answer": "C", "explanation": "The sliding window pattern maintains a range [left, right] and slides it to avoid redundant recalculations. It reduces O(n²) brute-force subarray problems to O(n). Common uses: maximum sum subarray, longest substring without repeating characters."},
                {"question": "What is the topological sort of a Directed Acyclic Graph (DAG)?", "options": {"A": "Sorting vertices alphabetically", "B": "A linear ordering of vertices such that for every directed edge u→v, u appears before v", "C": "Finding shortest path in a DAG", "D": "Detecting cycles in a graph"}, "correct_answer": "B", "explanation": "Topological sort produces a linear ordering respecting all edge directions in a DAG. It is used in dependency resolution, build systems, and course prerequisite scheduling. Implemented via DFS or Kahn's BFS-based algorithm."},
            ],
            "React": [
                {"question": "What is the Virtual DOM in React?", "options": {"A": "A direct copy of the browser's real DOM", "B": "A lightweight in-memory representation of the real DOM that React uses to efficiently batch and minimize actual DOM mutations", "C": "A DOM that only exists during server-side rendering", "D": "React's replacement for HTML"}, "correct_answer": "B", "explanation": "React maintains a Virtual DOM (a JS object tree). When state changes, React reconciles the new Virtual DOM with the previous one (diffing), computes minimal changes, and applies only those to the real DOM — minimizing expensive browser repaints."},
                {"question": "What does `useEffect(() => {}, [])` do?", "options": {"A": "Runs on every render", "B": "Runs only when the component is unmounted", "C": "Runs once after the initial render (equivalent to componentDidMount)", "D": "Never runs"}, "correct_answer": "C", "explanation": "An empty dependency array `[]` tells React to run the effect only after the first render. It is equivalent to `componentDidMount` in class components. Commonly used for API calls, subscriptions, or one-time setup."},
                {"question": "What is the purpose of `React.memo()`?", "options": {"A": "To memoize async function results", "B": "To prevent a functional component from re-rendering if its props have not changed", "C": "To cache API responses", "D": "To create a higher-order component"}, "correct_answer": "B", "explanation": "`React.memo` wraps a component and performs a shallow comparison of props. If props are the same between renders, React skips re-rendering the component and reuses the previous result, optimizing performance."},
                {"question": "What is prop drilling and how can it be avoided?", "options": {"A": "Passing props to deeply nested components through intermediate components that don't need them; avoided with Context API or state managers like Zustand", "B": "Using too many props in a single component", "C": "Drilling into nested state objects", "D": "Passing functions as props"}, "correct_answer": "A", "explanation": "Prop drilling means threading props through multiple component layers just to reach a deeply nested child. React Context API or libraries like Zustand/Redux allow global state access without manual prop passing."},
                {"question": "What is the difference between `useState` and `useReducer`?", "options": {"A": "They are identical", "B": "`useState` is for simple state; `useReducer` is better for complex state with multiple sub-values or when next state depends on previous via action dispatch", "C": "`useReducer` can only be used in class components", "D": "`useState` is deprecated"}, "correct_answer": "B", "explanation": "`useReducer` follows the Redux pattern: `(state, action) => newState`. It is ideal when state transitions are complex, involve multiple fields, or depend heavily on the previous state. `useState` is simpler for independent scalar values."},
                {"question": "What does the `key` prop do in React lists?", "options": {"A": "Encrypts the list data", "B": "Styles each list item", "C": "Helps React identify which items have changed, been added, or removed during reconciliation", "D": "Prevents duplicate rendering"}, "correct_answer": "C", "explanation": "React uses `key` during reconciliation to efficiently update lists. A stable, unique key (like an ID) helps React reuse existing DOM nodes rather than destroying and recreating them, improving performance and preserving component state."},
                {"question": "What is a custom hook in React?", "options": {"A": "A hook provided by React's core library", "B": "A function starting with `use` that encapsulates reusable stateful logic using other hooks", "C": "A class method that replaces lifecycle methods", "D": "A hook that only works with forms"}, "correct_answer": "B", "explanation": "Custom hooks are JavaScript functions prefixed with `use` that can call other hooks internally. They allow extracting and sharing stateful logic across components (e.g., `useFetch`, `useDebounce`, `useLocalStorage`)."},
                {"question": "What is React Suspense used for?", "options": {"A": "Pausing animations", "B": "Delaying component renders while waiting for async operations like lazy loading or data fetching", "C": "Error boundary handling", "D": "Server-side rendering"}, "correct_answer": "B", "explanation": "React Suspense shows a fallback UI (like a spinner) while waiting for lazy-loaded components (`React.lazy`) or data fetching. It coordinates async loading states declaratively at the component level."},
                {"question": "What does `useCallback` optimize?", "options": {"A": "Memoizes computed values", "B": "Memoizes function references so the same function instance is returned between renders unless dependencies change", "C": "Caches API responses", "D": "Replaces useEffect for async calls"}, "correct_answer": "B", "explanation": "`useCallback` returns a memoized function. Without it, a new function instance is created on every render, causing child components that receive it as props to unnecessarily re-render even if wrapped in `React.memo`."},
                {"question": "What is the React reconciliation algorithm called?", "options": {"A": "Virtual Rendering", "B": "Fiber", "C": "Diffing Engine", "D": "Shadow DOM"}, "correct_answer": "B", "explanation": "React Fiber is React's reconciliation engine (introduced in React 16). It breaks rendering work into units that can be paused, prioritized, and resumed — enabling features like Suspense, concurrent mode, and time-slicing."},
            ],
            "Java": [
                {"question": "What is the difference between `==` and `.equals()` in Java?", "options": {"A": "No difference", "B": "`==` compares object references (memory addresses); `.equals()` compares object content/value", "C": "`==` compares values; `.equals()` compares references", "D": "`.equals()` only works on primitives"}, "correct_answer": "B", "explanation": "For objects, `==` checks if both variables point to the same memory location. `.equals()` is overridden in classes like String to compare actual content. `\"abc\" == new String(\"abc\")` is false, but `.equals()` returns true."},
                {"question": "What is Java's garbage collection?", "options": {"A": "Manual memory deallocation", "B": "Automatic reclamation of heap memory occupied by objects no longer reachable", "C": "A utility to delete temp files", "D": "Memory allocation for new objects"}, "correct_answer": "B", "explanation": "Java's JVM automatically manages memory. The garbage collector identifies and removes objects with no live references. Algorithms include Mark-and-Sweep, G1GC, and ZGC for low-latency applications."},
                {"question": "What is the purpose of the `final` keyword in Java?", "options": {"A": "To mark a class as abstract", "B": "To prevent a variable from changing, a method from overriding, or a class from being subclassed", "C": "To declare a global variable", "D": "To make a method synchronized"}, "correct_answer": "B", "explanation": "`final` applied to a variable makes it a constant. On a method, it prevents subclass overriding. On a class (like `String`), it prevents inheritance. This enforces immutability and security."},
                {"question": "What is the difference between an Interface and an Abstract Class in Java?", "options": {"A": "They are identical", "B": "An interface can have no method implementations; abstract class can have concrete methods and state", "C": "Abstract classes support multiple inheritance; interfaces do not", "D": "Interfaces can extend classes"}, "correct_answer": "B", "explanation": "Abstract classes can have concrete methods, constructors, and instance variables. Interfaces (pre-Java 8) had only abstract methods. Java 8+ allows `default` methods in interfaces. A class can implement multiple interfaces but extend only one abstract class."},
                {"question": "What is method overloading vs method overriding?", "options": {"A": "They are the same", "B": "Overloading: multiple methods same name, different parameters (compile-time polymorphism); Overriding: subclass redefines parent method (runtime polymorphism)", "C": "Overriding changes method signature; overloading doesn't", "D": "Overloading only works with static methods"}, "correct_answer": "B", "explanation": "Overloading is resolved at compile time based on parameter types/count. Overriding is resolved at runtime using dynamic dispatch. The `@Override` annotation catches overriding mistakes at compile time."},
                {"question": "What is the Java Collections Framework?", "options": {"A": "A design pattern for organizing classes", "B": "A set of classes and interfaces providing reusable data structures like List, Set, Map, Queue", "C": "A garbage collection algorithm", "D": "Java's threading library"}, "correct_answer": "B", "explanation": "The JCF provides interfaces (List, Set, Map, Queue) and implementations (ArrayList, HashSet, HashMap, LinkedList). It enables type-safe, resizable data structures with built-in algorithms (sort, search, shuffle)."},
                {"question": "What is a `synchronized` method in Java?", "options": {"A": "A method that runs asynchronously", "B": "A method that allows only one thread to execute it at a time by acquiring the object's intrinsic lock", "C": "A method that runs faster due to JIT optimization", "D": "A static method"}, "correct_answer": "B", "explanation": "When a thread enters a `synchronized` method, it acquires the object's monitor lock. Other threads attempting to enter any `synchronized` method on the same object block until the lock is released, preventing race conditions."},
                {"question": "What is the purpose of `try-with-resources` in Java?", "options": {"A": "To catch multiple exceptions", "B": "To automatically close resources (like files, streams) after a try block, regardless of exceptions", "C": "To try multiple code paths", "D": "To improve performance of I/O operations"}, "correct_answer": "B", "explanation": "`try-with-resources` (Java 7+) automatically calls `.close()` on any object implementing `AutoCloseable` when the try block exits, even if an exception occurs. This eliminates boilerplate `finally` blocks for resource cleanup."},
                {"question": "What is the difference between `ArrayList` and `LinkedList` in Java?", "options": {"A": "No performance difference", "B": "ArrayList uses dynamic array (fast random access O(1)); LinkedList uses doubly-linked list (fast insertions/deletions O(1) at known position)", "C": "LinkedList is thread-safe; ArrayList is not", "D": "ArrayList can only store primitives"}, "correct_answer": "B", "explanation": "ArrayList provides O(1) get by index but O(n) insertions in the middle (shifting). LinkedList provides O(1) insertions/deletions at known positions but O(n) traversal to reach an index. Choose based on access pattern."},
                {"question": "What is Java's `volatile` keyword used for?", "options": {"A": "Making a variable constant", "B": "Preventing threads from caching the variable locally, ensuring all reads/writes go directly to main memory", "C": "Making a method run faster", "D": "Declaring a thread-local variable"}, "correct_answer": "B", "explanation": "`volatile` ensures visibility across threads. Without it, threads may cache variables in CPU registers. `volatile` guarantees that writes are immediately visible to other threads. Note: it does not ensure atomicity for compound operations."},
            ],
            "DevOps": [
                {"question": "What is the purpose of a `Dockerfile`?", "options": {"A": "To document a project's dependencies", "B": "A script that defines step-by-step instructions to build a Docker image", "C": "A YAML file for orchestrating containers", "D": "A configuration file for Nginx"}, "correct_answer": "B", "explanation": "A Dockerfile is a text script containing instructions (FROM, RUN, COPY, EXPOSE, CMD) that Docker executes sequentially to produce an immutable image. Each instruction creates a read-only layer in the image."},
                {"question": "What is the difference between Docker image and Docker container?", "options": {"A": "They are the same", "B": "Image is an immutable blueprint; container is a running instance of an image", "C": "Container is the blueprint; image is the runtime", "D": "Images run in production; containers are for testing"}, "correct_answer": "B", "explanation": "A Docker image is a read-only, layered filesystem snapshot. A container is a live, writable instance created from an image. You can run multiple containers from the same image simultaneously."},
                {"question": "What does CI/CD stand for and what does it enable?", "options": {"A": "Code Integration/Code Delivery", "B": "Continuous Integration/Continuous Delivery — automating code testing, building, and deployment pipelines", "C": "Container Infrastructure/Container Deployment", "D": "Code Isolation/Code Distribution"}, "correct_answer": "B", "explanation": "CI automatically builds and tests code on every commit. CD automatically deploys passing builds to staging/production. Together, CI/CD reduces manual errors, shortens release cycles, and improves code quality through automation."},
                {"question": "What is Kubernetes used for?", "options": {"A": "Building Docker images", "B": "Writing CI/CD pipelines", "C": "Orchestrating containerized applications across a cluster — managing scaling, self-healing, and rolling updates", "D": "A monitoring tool for microservices"}, "correct_answer": "C", "explanation": "Kubernetes (K8s) automates deployment, scaling, and management of containerized apps. Key concepts: Pods (container groups), Deployments (desired state management), Services (networking), and Ingress (HTTP routing)."},
                {"question": "What is the purpose of `docker-compose`?", "options": {"A": "To build optimized production Docker images", "B": "To define and run multi-container Docker applications using a YAML file", "C": "To push images to Docker Hub", "D": "To monitor container health"}, "correct_answer": "B", "explanation": "`docker-compose.yml` defines services (containers), networks, and volumes for a multi-container application. `docker-compose up` starts all defined services together. Ideal for local development with interconnected services like app + database + cache."},
                {"question": "What is infrastructure as Code (IaC)?", "options": {"A": "Writing application code for infrastructure teams", "B": "Managing and provisioning infrastructure through machine-readable configuration files instead of manual processes", "C": "A tool for monitoring infrastructure", "D": "Automated database migrations"}, "correct_answer": "B", "explanation": "IaC tools like Terraform and Ansible allow teams to define infrastructure (servers, networks, databases) in version-controlled code. This enables reproducible environments, drift detection, and automated provisioning across cloud providers."},
                {"question": "What is a reverse proxy and why is Nginx often used as one?", "options": {"A": "A proxy that forwards client requests to backend servers, providing load balancing, SSL termination, and caching", "B": "A database connection pool", "C": "A firewall for blocking malicious requests", "D": "A Docker networking component"}, "correct_answer": "A", "explanation": "A reverse proxy sits between clients and backend servers. Nginx is popular as a reverse proxy because it handles thousands of concurrent connections efficiently (event-driven model), terminates SSL, and distributes load across multiple app instances."},
                {"question": "What is blue-green deployment?", "options": {"A": "Deploying to two different cloud providers simultaneously", "B": "A technique where two identical environments run simultaneously, traffic switches from the old (blue) to new (green) with instant rollback capability", "C": "Color-coding deployment stages", "D": "A Kubernetes deployment strategy"}, "correct_answer": "B", "explanation": "Blue-green deployment maintains two identical production environments. After deploying to green and validating it, traffic is switched from blue to green. If issues arise, traffic instantly reverts to blue, eliminating downtime and enabling zero-risk rollbacks."},
                {"question": "What is a Kubernetes Pod?", "options": {"A": "A Docker image stored in a registry", "B": "The smallest deployable unit in Kubernetes, containing one or more tightly coupled containers sharing network and storage", "C": "A configuration file for deployments", "D": "A namespace for services"}, "correct_answer": "B", "explanation": "A Pod is K8s's atomic deployment unit. Containers in a Pod share the same IP address, localhost network, and volumes. Pods are ephemeral — Deployments manage creating and replacing them to maintain desired state."},
                {"question": "What does `git rebase` do compared to `git merge`?", "options": {"A": "They are identical", "B": "Merge creates a merge commit; rebase rewrites commit history by moving commits to the tip of the target branch for a linear history", "C": "Rebase deletes branches; merge keeps them", "D": "Merge is for hotfixes; rebase is for features"}, "correct_answer": "B", "explanation": "`git merge` preserves the complete history with a merge commit. `git rebase` replays commits on top of the target branch, rewriting SHA hashes for a clean, linear history. Rebase is preferred for feature branches; merge for integration into main."},
            ],
            "Behavioral": [
                {"question": "In the STAR method for answering behavioral interview questions, what does 'A' stand for?", "options": {"A": "Analysis", "B": "Assumption", "C": "Action", "D": "Achievement"}, "correct_answer": "C", "explanation": "STAR = Situation, Task, Action, Result. 'A' stands for Action — describing the specific steps YOU took to address the challenge. This is the most critical part as interviewers evaluate your thinking and decision-making skills."},
                {"question": "What is the best way to answer 'Tell me about yourself' in an interview?", "options": {"A": "Recite your resume bullet by bullet", "B": "Give a structured 2-minute narrative: current role/skills → relevant past experience → why this role", "C": "Talk about your hobbies and personal life", "D": "Say you prefer to let your work speak for itself"}, "correct_answer": "B", "explanation": "The ideal answer follows Present-Past-Future: briefly state your current position and key skills, highlight relevant past experience or projects, then explain why you're excited about this specific role. Keep it under 2 minutes and tailor it to the job."},
                {"question": "How should you handle a question you don't know the answer to in a technical interview?", "options": {"A": "Make up a plausible-sounding answer", "B": "Say 'I don't know' and stay silent", "C": "Acknowledge you're unsure, reason through what you do know, and explain how you would find the answer", "D": "Ask the interviewer to skip the question"}, "correct_answer": "C", "explanation": "Interviewers value intellectual honesty and problem-solving approach. Saying 'I'm not certain, but my understanding is X and I would verify by Y' demonstrates critical thinking. Attempting to reason through it is always better than pretending to know."},
                {"question": "When asked 'What is your greatest weakness?', the best approach is:", "options": {"A": "Say you have no weaknesses", "B": "Name a real, relevant weakness and explain specific steps you are taking to improve it", "C": "Name a strength disguised as a weakness (e.g., 'I work too hard')", "D": "Redirect to your strengths"}, "correct_answer": "B", "explanation": "Interviewers see through fake weaknesses. A genuine weakness (e.g., 'I used to struggle with presenting technical findings to non-technical stakeholders, so I've been practicing by leading team knowledge-sharing sessions') shows self-awareness and growth mindset."},
                {"question": "You disagree with your team lead's technical decision. What should you do?", "options": {"A": "Implement your own approach without telling anyone", "B": "Escalate directly to upper management", "C": "Raise your concern privately with data/evidence, discuss tradeoffs respectfully, then commit to the team decision", "D": "Refuse to implement the decision"}, "correct_answer": "C", "explanation": "The principle 'Disagree and Commit' means voicing concerns through proper channels with evidence, not personal opinions. Once a decision is made by the team, you align and execute together. This demonstrates professionalism and collaborative maturity."},
                {"question": "What does 'ownership mentality' mean in a professional context?", "options": {"A": "Claiming credit for team achievements", "B": "Taking end-to-end responsibility for your work — proactively identifying and fixing issues without being told", "C": "Managing other team members", "D": "Owning company equity"}, "correct_answer": "B", "explanation": "Ownership means treating work as if it's your product — proactively catching issues, communicating blockers early, and going beyond the minimum definition of done. Amazon's Leadership Principles explicitly list 'Ownership' as a core behavior."},
                {"question": "How do you prioritize tasks when you have multiple competing deadlines?", "options": {"A": "Work on the easiest tasks first", "B": "Use the Eisenhower Matrix (urgency × importance), communicate with stakeholders, and break tasks into milestones", "C": "Work only on what your manager assigns", "D": "Take on all tasks simultaneously"}, "correct_answer": "B", "explanation": "The Eisenhower Matrix categorizes tasks by urgency and importance. Urgent + important tasks come first. Communicating early with stakeholders about tradeoffs prevents surprises. Breaking large tasks into milestones allows parallel progress and early feedback."},
                {"question": "What is a growth mindset and why do employers value it?", "options": {"A": "The belief that intelligence is fixed and talent determines success", "B": "The belief that abilities and skills can be developed through dedication, feedback, and effort", "C": "Focusing only on financial growth", "D": "Setting extremely high targets"}, "correct_answer": "B", "explanation": "Carol Dweck's growth mindset research shows that people who believe skills can be developed embrace challenges, persist through setbacks, and outperform those with a fixed mindset. Employers value it because technology changes rapidly and continuous learning is essential."},
                {"question": "You made a significant mistake that impacted your team. What is the best course of action?", "options": {"A": "Hide the mistake and fix it quietly", "B": "Blame the unclear requirements", "C": "Immediately acknowledge the mistake, take responsibility, assess the impact, and propose a concrete action plan to fix it", "D": "Wait to see if anyone notices"}, "correct_answer": "C", "explanation": "Transparency builds trust. Promptly disclosing mistakes allows the team to respond quickly. Taking responsibility (not blame) and proposing solutions demonstrates maturity. Most interviewers specifically look for this behavior when asking about 'a time you failed'."},
                {"question": "What is 'active listening' in a professional setting?", "options": {"A": "Waiting for your turn to speak", "B": "Fully concentrating on the speaker, understanding their message, asking clarifying questions, and paraphrasing to confirm understanding", "C": "Taking notes during meetings", "D": "Listening to multiple conversations at once"}, "correct_answer": "B", "explanation": "Active listening involves giving full attention, maintaining eye contact, not interrupting, paraphrasing ('So what I'm hearing is...'), and asking follow-up questions. It prevents miscommunication and makes colleagues feel valued — a critical soft skill for collaboration."},
            ],
        }

        # Normalize topic key
        topic_map = {
            "python": "Python", "python development": "Python",
            "sql": "SQL", "sql databases": "SQL", "sql databases & aggregations": "SQL",
            "machine learning": "Machine Learning", "machine learning engineering": "Machine Learning", "ml": "Machine Learning",
            "dsa": "DSA", "data structures": "DSA", "algorithms": "DSA",
            "react": "React", "javascript": "React", "react/javascript": "React",
            "java": "Java", "java development": "Java",
            "devops": "DevOps", "docker": "DevOps", "devops/docker": "DevOps",
            "behavioral": "Behavioral", "behavioral & teamwork (hr)": "Behavioral", "hr": "Behavioral",
        }

        key = topic_map.get(topic.lower().strip(), None)
        if key and key in banks:
            questions = banks[key]
        else:
            # Default fallback: mix of Python + DSA questions
            questions = banks["Python"][:5] + banks["DSA"][:5]

        # Add question_number field and shuffle for freshness
        import random
        shuffled = random.sample(questions, min(10, len(questions)))
        return [{"question_number": i + 1, **q} for i, q in enumerate(shuffled)]


# Singleton instance
llm_client_service = LLMClientService()
