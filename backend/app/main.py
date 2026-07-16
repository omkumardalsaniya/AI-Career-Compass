import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routes import auth, career, resume, interview, chat, dashboard

# Setup logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("career_compass")

# Create database tables dynamically for easy local development
# In production, we'd use Alembic. But for final-year project, this is robust and auto-configures out-of-the-box.
try:
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Database initialization failed: {e}")

# Create FastAPI instance
app = FastAPI(
    title="AI Career Compass API",
    description="Your Personalized AI Career Coach - Flagship Final Year Project Backend",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS Middleware
# Allows development server (Vite uses 5173 by default) to connect to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev simplicity, allows all. Restrict in prod.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(career.router)
app.include_router(resume.router)
app.include_router(interview.router)
app.include_router(chat.router)
app.include_router(dashboard.router)

# Global Exception Handler for clean JSON responses
@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global Exception caught: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"An unexpected error occurred: {str(exc)}"}
    )

# Root Endpoint
@app.get("/")
def read_root():
    return {
        "status": "online",
        "project": "AI Career Compass",
        "role": "Your Personalized AI Career Coach",
        "docs": "/docs"
    }
