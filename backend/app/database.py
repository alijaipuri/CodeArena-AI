from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all tables and indexes."""
    from app.models import problem, user  # noqa: F401
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        # Full-text search index
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_problems_search
            ON problems USING GIN (to_tsvector('english', title || ' ' || COALESCE(description, '')));
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_problems_topics
            ON problems USING GIN (topics);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_problems_difficulty
            ON problems (difficulty);
        """))
        conn.commit()
    logger.info("✅ Database initialized successfully")
