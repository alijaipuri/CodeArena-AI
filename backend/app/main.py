from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
from app.database import init_db
from app.routes import problems, submissions, ai_tutor
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 CodeArena AI starting up...")
    init_db()
    logger.info(f"✅ Backend running on port {settings.BACKEND_PORT}")
    yield
    logger.info("🛑 CodeArena AI shutting down...")


app = FastAPI(
    title="CodeArena AI",
    description="Next-gen AI-native DSA mastery platform",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(problems.router)
app.include_router(submissions.router)
app.include_router(ai_tutor.router)


@app.get("/")
async def root():
    return {
        "name": "CodeArena AI",
        "version": "2.0.0",
        "status": "🟢 Online",
        "model": settings.LLM_MODEL,
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "environment": settings.ENVIRONMENT}
