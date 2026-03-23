from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from groq import Groq
from app.core.config import settings
from app.database import get_db
from app.models.problem import Problem
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ai", tags=["AI Tutor"])

# ============================================================
# ⚠️  GROQ CLIENT — uses GROQ_API_KEY from .env
# ============================================================
client = Groq(api_key=settings.GROQ_API_KEY)


class HintRequest(BaseModel):
    problem_slug: str
    user_code: str
    conversation_history: Optional[List[dict]] = []
    hint_level: int = 1  # 1=gentle, 2=medium, 3=strong


class ReviewRequest(BaseModel):
    problem_slug: str
    user_code: str
    language: str = "python"


class NeuroRequest(BaseModel):
    emotion: str  # frustrated, focused, happy, confused, bored
    current_problem_slug: str
    difficulty: str


SOCRATIC_SYSTEM = """You are an elite DSA coach on CodeArena AI. Your role is Socratic — guide 
with questions, never give full solutions. You adapt to the user's emotion and cognitive state.

Rules:
- NEVER write complete solutions
- Ask guiding questions that lead to insights
- Use analogies for hard concepts
- If user is frustrated: be extra encouraging, suggest simpler sub-problems
- If user is focused: go deeper, challenge with edge cases
- Celebrate breakthroughs with genuine enthusiasm
- Reference time/space complexity naturally
- Keep responses concise (max 150 words unless explaining a concept)
"""


@router.post("/hint")
async def get_hint(req: HintRequest, db: Session = Depends(get_db)):
    """Socratic hint — never gives full solution."""
    problem = db.query(Problem).filter(Problem.slug == req.problem_slug).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    hint_intensity = {
        1: "Give a very gentle nudge — just one small conceptual question.",
        2: "Give a medium hint — point toward the right data structure or algorithm family.",
        3: "Give a strong hint — describe the approach without code.",
    }

    messages = [{"role": "system", "content": SOCRATIC_SYSTEM}]
    messages += req.conversation_history

    user_msg = f"""
Problem: {problem.title} ({problem.difficulty})
Description: {problem.description[:500] if problem.description else 'N/A'}

User's current code:
```
{req.user_code[:1000] if req.user_code else 'No code yet'}
```

Hint level: {hint_intensity.get(req.hint_level, hint_intensity[1])}
"""
    messages.append({"role": "user", "content": user_msg})

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        max_tokens=settings.LLM_MAX_TOKENS,
        temperature=settings.LLM_TEMPERATURE,
    )

    return {
        "hint": response.choices[0].message.content,
        "model": settings.LLM_MODEL,
        "hint_level": req.hint_level,
    }


@router.post("/review")
async def review_code(req: ReviewRequest, db: Session = Depends(get_db)):
    """Review user's code for correctness, complexity, style."""
    problem = db.query(Problem).filter(Problem.slug == req.problem_slug).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    prompt = f"""Review this {req.language} solution for: {problem.title}
```{req.language}
{req.user_code[:2000]}
```

Provide:
1. Correctness analysis (edge cases missed?)
2. Time complexity (what is it, can it be better?)
3. Space complexity
4. Code quality (naming, structure)
5. One improvement suggestion

Be specific, encouraging, and educational. No full rewrites."""

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": SOCRATIC_SYSTEM},
            {"role": "user", "content": prompt}
        ],
        max_tokens=1200,
        temperature=0.5,
    )

    return {
        "review": response.choices[0].message.content,
        "language": req.language,
        "problem": problem.title,
    }


@router.post("/similar")
async def generate_similar(slug: str, db: Session = Depends(get_db)):
    """Generate a similar problem for extra practice."""
    problem = db.query(Problem).filter(Problem.slug == slug).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    prompt = f"""Based on this problem: {problem.title} (Topics: {problem.topics})

Generate a NEW similar coding problem with:
- A creative real-world scenario
- Same core concept but different context
- Clear input/output examples
- Constraints
- Difficulty: {problem.difficulty}

Format as JSON:
{{
  "title": "...",
  "description": "...",
  "examples": [{{"input": "...", "output": "...", "explanation": "..."}}],
  "constraints": ["..."],
  "hint": "..."
}}"""

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000,
        temperature=0.9,
    )

    return {"similar_problem": response.choices[0].message.content}


@router.post("/neuro-adapt")
async def neuro_adapt(req: NeuroRequest, db: Session = Depends(get_db)):
    """Suggest next problem based on detected emotion."""
    emotion_map = {
        "frustrated": ("easier", -1),
        "confused": ("easier", -1),
        "bored": ("harder", 1),
        "focused": ("similar", 0),
        "happy": ("similar", 0),
    }

    action, diff_shift = emotion_map.get(req.emotion.lower(), ("similar", 0))
    diff_order = ["Easy", "Medium", "Hard"]

    current_idx = diff_order.index(req.difficulty) if req.difficulty in diff_order else 1
    target_idx = max(0, min(2, current_idx + diff_shift))
    target_diff = diff_order[target_idx]

    # Find a suitable problem
    problem = db.query(Problem)\
                .filter(Problem.difficulty == target_diff)\
                .order_by(Problem.acceptance_rate.desc().nullslast())\
                .first()

    advice_map = {
        "frustrated": "😤 Take a breath! Here's a slightly easier problem to rebuild confidence.",
        "confused": "🤔 Let's step back. Try this simpler problem to solidify the concept.",
        "bored": "🚀 You're on fire! Level up with this harder challenge.",
        "focused": "🎯 You're in the zone! Here's a similar problem to keep momentum.",
        "happy": "😊 Great energy! Keep it up with this next challenge.",
    }

    return {
        "emotion_detected": req.emotion,
        "action": action,
        "suggested_problem": {
            "slug": problem.slug if problem else None,
            "title": problem.title if problem else None,
            "difficulty": problem.difficulty if problem else None,
        },
        "message": advice_map.get(req.emotion.lower(), "Keep going!"),
    }


@router.post("/explain-concept")
async def explain_concept(concept: str, context: Optional[str] = None):
    """Explain a DSA concept with visuals (ASCII art) and examples."""
    prompt = f"""Explain the DSA concept: "{concept}"
{f'Context: {context}' if context else ''}

Include:
1. One-line intuition (ELI5)
2. When to use it (pattern recognition)
3. ASCII visualization if applicable
4. Time/Space complexity
5. One classic problem example
6. Common pitfalls

Make it memorable and visual. Use emojis strategically."""

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500,
        temperature=0.7,
    )

    return {"explanation": response.choices[0].message.content, "concept": concept}
