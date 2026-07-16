import os
import logging
import chromadb
from chromadb.api.types import Documents, Embeddings, EmbeddingFunction
from sentence_transformers import SentenceTransformer

logger = logging.getLogger("career_compass.rag_indexer")

# Career Guidance Knowledge Base Corpus (used to seed VectorDB)
KNOWLEDGE_BASE_DOCS = [
    {
        "title": "What should I learn after Python?",
        "content": (
            "After learning Python, the path forward depends on your career goal. "
            "For AI/ML: Master NumPy (array operations) and Pandas (data frames) for data handling. "
            "Then, learn Scikit-learn for supervised/unsupervised Machine Learning concepts (regression, classification, clustering). "
            "For Backend Development: Master FastAPI or Django. FastAPI is highly favored for microservices and AI routing. "
            "Learn database interactions using SQL (PostgreSQL) and ORMs like SQLAlchemy. "
            "For all roles: Learn Git/GitHub for version control, basic DSA (arrays, strings, hash maps), and containerization (Docker)."
        )
    },
    {
        "title": "Should I learn Django or FastAPI?",
        "content": (
            "Django is a full-stack, 'batteries-included' web framework. It provides a built-in ORM, admin panel, "
            "and template engine. Choose Django if you need to build a traditional monolithic web application rapidly. "
            "FastAPI is modern, extremely fast (async/await native), and lightweight. It automatically generates "
            "Swagger API docs and is perfect for building RESTful microservices, API layers for ML/AI models, and single-page app backends. "
            "In modern placements, recruiters favor FastAPI because it demonstrates knowledge of REST APIs and async Python."
        )
    },
    {
        "title": "Which AI/ML field pays more or has more demand?",
        "content": (
            "Currently, Generative AI engineering and ML Operations (MLOps) are in highest demand and command premium salaries. "
            "A Machine Learning Engineer focusing on model deployment, fine-tuning LLMs, and RAG systems (retrieval-augmented generation) "
            "is highly sought after. Data Scientists focus more on analytical insights and predictive modeling. "
            "Computer Vision and NLP specialists are also highly valued in automated visual inspection, robotics, and conversational AI. "
            "To qualify for high-paying roles, build projects demonstrating model training (Scikit-Learn/PyTorch) AND deployment (Docker/APIs)."
        )
    },
    {
        "title": "Data Structures and Algorithms (DSA) preparation guidelines",
        "content": (
            "To clear product company interviews, focus on the following DSA topics: "
            "1. Arrays and Hashing (Time Complexity O(1) lookups). "
            "2. Two Pointers & Sliding Window techniques (Optimizing nested loops). "
            "3. Linked Lists, Stacks, and Queues. "
            "4. Trees and Graphs (specifically BFS and DFS traversals). "
            "5. Recursion and Backtracking (bases of Dynamic Programming). "
            "Spend time solving 100-150 curated LeetCode questions rather than memorizing algorithms. "
            "Always analyze the Time and Space Complexity of your code during mock interviews."
        )
    },
    {
        "title": "System Design Basics for Entry-Level Engineers",
        "content": (
            "For final-year engineering students, interviewers expect basic system design literacy: "
            "1. Client-Server Architecture and HTTP protocol fundamentals. "
            "2. Horizontal vs Vertical Scaling (adding more servers vs upgrading hardware). "
            "3. Load Balancers (distributing network traffic across server pools). "
            "4. Caching: Understand how Redis caches database responses in memory to reduce latency. "
            "5. Database Choice: Relational (PostgreSQL for ACID compliance) vs Non-Relational (MongoDB for unstructured logs/JSON). "
            "6. Message Queues (RabbitMQ/Celery) for running heavy backend tasks asynchronously."
        )
    }
]

# Custom local embedding function wrapper for ChromaDB
class LocalSentenceTransformerEmbeddingFunction(EmbeddingFunction):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        try:
            logger.info(f"Loading SentenceTransformer model: {model_name}...")
            self.model = SentenceTransformer(model_name)
            logger.info("SentenceTransformer model loaded successfully.")
            self.failed = False
        except Exception as e:
            logger.error(f"Failed to load SentenceTransformer: {e}. Running RAG in fallback mode.")
            self.failed = True

    def __call__(self, input: Documents) -> Embeddings:
        if self.failed:
            # Fallback dummy embedding (zero vector) to prevent app crash
            return [[0.0] * 384 for _ in input]
        return self.model.encode(input).tolist()


class RAGIndexerService:
    def __init__(self):
        self.persist_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data",
            "chroma_db"
        )
        os.makedirs(self.persist_dir, exist_ok=True)
        self.embedding_fn = LocalSentenceTransformerEmbeddingFunction()
        self.client = None
        self.collection = None
        self.initialize_db()

    def initialize_db(self):
        """Initializes ChromaDB client and seeds default documents."""
        try:
            self.client = chromadb.PersistentClient(path=self.persist_dir)
            
            # Get or create vector collection
            self.collection = self.client.get_or_create_collection(
                name="career_guidance",
                embedding_function=self.embedding_fn
            )
            
            # Seed documents if database is empty
            if self.collection.count() == 0:
                logger.info("Seeding Vector DB with career guidance corpus...")
                ids = [f"doc_{i}" for i in range(len(KNOWLEDGE_BASE_DOCS))]
                documents = [doc["content"] for doc in KNOWLEDGE_BASE_DOCS]
                metadatas = [{"title": doc["title"]} for doc in KNOWLEDGE_BASE_DOCS]
                
                self.collection.add(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas
                )
                logger.info(f"Successfully indexed {self.collection.count()} career advice documents.")
            else:
                logger.info(f"Vector DB already initialized. Contains {self.collection.count()} entries.")
                
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}. RAG queries will use heuristic local lookup.", exc_info=True)
            self.client = None
            self.collection = None

    def search_similar_documents(self, query: str, limit: int = 2) -> list:
        """Queries the vector database for documents matching the user request."""
        if not query:
            return []

        # If ChromaDB and embeddings are active, use vector query
        if self.collection and not self.embedding_fn.failed:
            try:
                results = self.collection.query(
                    query_texts=[query],
                    n_results=limit
                )
                
                documents = results.get("documents", [[]])[0]
                metadatas = results.get("metadatas", [[]])[0]
                
                output = []
                for doc, meta in zip(documents, metadatas):
                    output.append({
                        "content": doc,
                        "title": meta.get("title", "Career Guide")
                    })
                return output
            except Exception as e:
                logger.error(f"Vector query failed: {e}. Falling back to simple keyword matching.")

        # Heuristic Text Similarity Fallback
        return self._keyword_search_fallback(query, limit)

    def _keyword_search_fallback(self, query: str, limit: int) -> list:
        """Fallback keyword-frequency overlapping document search."""
        query_words = set(query.lower().split())
        scored_docs = []
        
        for doc in KNOWLEDGE_BASE_DOCS:
            doc_words = set(doc["content"].lower().split())
            overlap = len(query_words.intersection(doc_words))
            scored_docs.append((overlap, doc))
            
        # Sort by overlap score descending
        scored_docs = sorted(scored_docs, key=lambda x: x[0], reverse=True)
        
        output = []
        for score, doc in scored_docs[:limit]:
            # Only return documents that have at least some keyword correlation
            if score > 0:
                output.append({
                    "content": doc["content"],
                    "title": doc["title"]
                })
        
        # If no correlation found, return default documents
        if not output:
            output = [{"content": KNOWLEDGE_BASE_DOCS[0]["content"], "title": KNOWLEDGE_BASE_DOCS[0]["title"]}]
            
        return output

# Singleton instance
rag_indexer_service = RAGIndexerService()
