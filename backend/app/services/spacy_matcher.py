import spacy
from spacy.matcher import PhraseMatcher
import re
import logging

logger = logging.getLogger("career_compass.spacy_matcher")

# Predefined dictionary of technical skills across fields
SKILLS_DICTIONARY = [
    # Languages
    "python", "javascript", "typescript", "c++", "java", "c#", "go", "golang", "rust", "ruby", 
    "swift", "kotlin", "php", "sql", "html", "css", "bash", "r", "scala", "julia",
    
    # Backend & Web
    "fastapi", "django", "flask", "node.js", "express", "spring boot", "laravel", 
    "asp.net", "graphql", "rest api", "restful", "microservices", "websockets", "grpc",
    
    # Frontend
    "react", "angular", "vue.js", "next.js", "tailwind css", "bootstrap", "redux", "jquery",
    
    # Database & Caching
    "postgresql", "mysql", "mongodb", "sqlite", "redis", "elasticsearch", "cassandra", 
    "firebase", "dynamodb", "oracle", "mariadb",
    
    # Cloud & DevOps
    "docker", "kubernetes", "aws", "amazon web services", "azure", "gcp", "google cloud", 
    "jenkins", "ci/cd", "terraform", "ansible", "nginx", "github actions", "git", "linux", "unix",
    
    # Machine Learning & Data Science
    "machine learning", "deep learning", "artificial intelligence", "nlp", "natural language processing",
    "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "pandas", 
    "numpy", "scipy", "tableau", "powerbi", "excel", "matplotlib", "seaborn", "data analysis", 
    "data science", "neural networks", "llm", "rag", "langchain", "vector database", "chromadb", "faiss",
    
    # Software Engineering & Design
    "oop", "object oriented programming", "dsa", "data structures", "algorithms", 
    "system design", "agile", "scrum", "unit testing", "integration testing", "pytest"
]

class SpacyMatcherService:
    def __init__(self):
        self.nlp = None
        self.matcher = None
        self.load_spacy()

    def load_spacy(self):
        """Loads spaCy model and compiles phrase matches."""
        try:
            # Load English pipeline (disable parser and ner for extreme speed, keep only tokenizer)
            self.nlp = spacy.load("en_core_web_sm", disable=["ner", "parser", "lemmatizer"])
            
            # PhraseMatcher configured to match lowercase text
            self.matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
            
            # Convert dictionary into spaCy doc patterns
            patterns = [self.nlp.make_doc(skill) for skill in SKILLS_DICTIONARY]
            self.matcher.add("SKILL_MATCHES", patterns)
            
            logger.info("spaCy English model and PhraseMatcher initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to load spaCy model: {e}. Falling back to regex parser.", exc_info=True)
            self.nlp = None
            self.matcher = None

    def extract_skills(self, text: str) -> list:
        """Extracts skills matching our technical vocabulary from the raw text."""
        if not text:
            return []

        # If spaCy successfully loaded, use PhraseMatcher
        if self.nlp and self.matcher:
            try:
                doc = self.nlp(text)
                matches = self.matcher(doc)
                extracted = set()
                
                for match_id, start, end in matches:
                    span = doc[start:end]
                    # Format skill nicely (standardize casing to look professional)
                    extracted.add(self._standardize_skill_casing(span.text))
                    
                return sorted(list(extracted))
            except Exception as e:
                logger.error(f"spaCy Skill extraction failed: {e}. Falling back to regex.", exc_info=True)

        # Heuristic Regex Fallback
        return self._regex_skills_fallback(text)

    def extract_contact_info(self, text: str) -> dict:
        """Extracts email and phone numbers from resume text using regular expressions."""
        email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
        phone_pattern = r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"
        
        emails = re.findall(email_pattern, text)
        phones = re.findall(phone_pattern, text)
        
        return {
            "emails": list(set(emails)),
            "phones": list(set(phones))
        }

    def _standardize_skill_casing(self, skill_text: str) -> str:
        """Returns standard capitalization for technical terms (e.g. python -> Python, aws -> AWS)."""
        lower = skill_text.lower().strip()
        
        # Exact casing mapping
        casing_map = {
            "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", 
            "c++": "C++", "java": "Java", "c#": "C#", "go": "Go", "golang": "Go", 
            "rust": "Rust", "ruby": "Ruby", "swift": "Swift", "kotlin": "Kotlin", 
            "php": "PHP", "sql": "SQL", "html": "HTML", "css": "CSS", "bash": "Bash", 
            "fastapi": "FastAPI", "django": "Django", "flask": "Flask", "node.js": "Node.js", 
            "react": "React", "angular": "Angular", "next.js": "Next.js", "redux": "Redux",
            "postgresql": "PostgreSQL", "mysql": "MySQL", "mongodb": "MongoDB", "sqlite": "SQLite", 
            "redis": "Redis", "aws": "AWS", "gcp": "GCP", "azure": "Azure", "docker": "Docker", 
            "kubernetes": "Kubernetes", "ci/cd": "CI/CD", "github actions": "GitHub Actions", 
            "tensorflow": "TensorFlow", "pytorch": "PyTorch", "keras": "Keras", "scikit-learn": "Scikit-learn", 
            "sklearn": "Scikit-learn", "pandas": "Pandas", "numpy": "NumPy", "tableau": "Tableau", 
            "powerbi": "PowerBI", "dsa": "DSA", "oop": "OOP"
        }
        
        if lower in casing_map:
            return casing_map[lower]
        
        # Capitalize words by default
        return skill_text.title()

    def _regex_skills_fallback(self, text: str) -> list:
        """Fallback keyword matcher utilizing regular expressions."""
        text_lower = text.lower()
        matched_skills = set()
        
        for skill in SKILLS_DICTIONARY:
            # Word boundary check to avoid substring matches (e.g. 'c' matching in 'cat')
            # For special symbols like C++ or .NET, use custom boundary handling
            escaped_skill = re.escape(skill)
            if "++" in skill or "#" in skill or "." in skill:
                pattern = rf"(?:^|[\s,;]){escaped_skill}(?:$|[\s,;])"
            else:
                pattern = rf"\b{escaped_skill}\b"
                
            if re.search(pattern, text_lower):
                matched_skills.add(self._standardize_skill_casing(skill))
                
        return sorted(list(matched_skills))

# Singleton instance
spacy_matcher_service = SpacyMatcherService()
