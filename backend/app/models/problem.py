from sqlalchemy import Column, Integer, String, Text, Float, ARRAY, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.database import Base

class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    leetcode_id = Column(String(10), unique=True, nullable=False, index=True)
    title = Column(Text, nullable=False)
    slug = Column(String(150), unique=True, nullable=False)
    difficulty = Column(String(10), nullable=False)  # Easy / Medium / Hard
    description = Column(Text)
    examples = Column(JSONB)
    constraints = Column(JSONB)
    topics = Column(ARRAY(Text))
    acceptance_rate = Column(Float)
    code_snippets = Column(JSONB)
    hints = Column(ARRAY(Text))
    solution_approach = Column(Text)  # AI-generated approach
    time_complexity = Column(String(50))
    space_complexity = Column(String(50))
    created_at = Column(TIMESTAMP, server_default=func.now())
