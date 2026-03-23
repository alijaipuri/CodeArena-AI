from sqlalchemy import Column, Integer, String, Text, ARRAY, TIMESTAMP, Boolean, Float
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(150), unique=True, nullable=False, index=True)
    hashed_password = Column(Text, nullable=False)
    avatar_url = Column(Text, default="")
    is_active = Column(Boolean, default=True)

    # Progress tracking
    solved_problems = Column(ARRAY(Integer), default=[])
    attempted_problems = Column(ARRAY(Integer), default=[])
    streak_days = Column(Integer, default=0)
    total_points = Column(Integer, default=0)
    rank = Column(String(20), default="Newbie")

    # NeuroAdaptive profile
    neuro_profile = Column(JSONB, default={})
    preferred_topics = Column(ARRAY(Text), default=[])
    difficulty_preference = Column(String(10), default="Medium")

    # Fine-tune
    personal_adapter_path = Column(Text, default="")
    fine_tune_sessions = Column(Integer, default=0)

    created_at = Column(TIMESTAMP, server_default=func.now())
