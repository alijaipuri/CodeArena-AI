from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text, func, or_
from typing import Optional, List
from app.database import get_db
from app.models.problem import Problem
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/problems", tags=["Problems"])


class ProblemOut(BaseModel):
    id: int
    leetcode_id: str
    title: str
    slug: str
    difficulty: str
    topics: Optional[List[str]] = []
    acceptance_rate: Optional[float] = None
    description: Optional[str] = None
    examples: Optional[dict] = None
    constraints: Optional[dict] = None
    hints: Optional[List[str]] = []
    code_snippets: Optional[dict] = None
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None

    class Config:
        from_attributes = True


@router.get("/", response_model=dict)
async def get_problems(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    topics: Optional[str] = Query(None),  # comma-separated
    sort_by: Optional[str] = Query("id"),
    db: Session = Depends(get_db)
):
    """Get paginated problems with search + filters."""
    query = db.query(Problem)

    # Full-text search
    if search:
        search_filter = text(
            "to_tsvector('english', title || ' ' || COALESCE(description, '')) "
            "@@ plainto_tsquery('english', :q)"
        ).bindparams(q=search)
        query = query.filter(search_filter)

    # Difficulty filter
    if difficulty:
        diffs = [d.strip().capitalize() for d in difficulty.split(",")]
        query = query.filter(Problem.difficulty.in_(diffs))

    # Topic filter
    if topics:
        topic_list = [t.strip() for t in topics.split(",")]
        query = query.filter(Problem.topics.overlap(topic_list))

    # Sort
    sort_map = {
        "id": Problem.id,
        "difficulty": Problem.difficulty,
        "acceptance": Problem.acceptance_rate,
        "title": Problem.title,
    }
    order_col = sort_map.get(sort_by, Problem.id)
    query = query.order_by(order_col)

    total = query.count()
    problems = query.offset((page - 1) * limit).limit(limit).all()

    # Difficulty counts
    counts = db.query(Problem.difficulty, func.count(Problem.id))\
               .group_by(Problem.difficulty).all()
    difficulty_counts = {row[0]: row[1] for row in counts}

    return {
        "problems": [ProblemOut.from_orm(p) for p in problems],
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit,
        "difficulty_counts": difficulty_counts,
    }


@router.get("/topics", response_model=List[str])
async def get_all_topics(db: Session = Depends(get_db)):
    """Return all unique topics."""
    result = db.execute(text("SELECT DISTINCT UNNEST(topics) AS topic FROM problems ORDER BY topic")).fetchall()
    return [row[0] for row in result if row[0]]


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Platform-wide stats."""
    total = db.query(func.count(Problem.id)).scalar()
    counts = db.query(Problem.difficulty, func.count(Problem.id)).group_by(Problem.difficulty).all()
    return {
        "total_problems": total,
        "by_difficulty": {row[0]: row[1] for row in counts},
    }


@router.get("/{slug}", response_model=ProblemOut)
async def get_problem(slug: str, db: Session = Depends(get_db)):
    """Get single problem by slug."""
    problem = db.query(Problem).filter(Problem.slug == slug).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return ProblemOut.from_orm(problem)
