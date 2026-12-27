"""
Artha — FastAPI Backend
-----------------------
Single entry-point for the financial advisory API.
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from llm_service import generate_financial_plan, summarize_plan
from risk_engine import QuizAnswers, evaluate

# Load .env for GEMINI_API_KEY
load_dotenv()

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Artha API",
    description="Artha AI — personalised financial advisory engine",
    version="1.0.0",
)

# CORS — read allowed origins from env, defaulting to local Vite dev servers
_raw_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)
_allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials="*" not in _allowed_origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class SummarizeRequest(BaseModel):
    """Request body for the summarize endpoint."""

    plan: str = Field(..., min_length=1, max_length=50_000)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/")
async def health():
    """Simple health-check."""
    return {"status": "ok", "service": "Artha API"}


@app.post("/api/evaluate")
async def evaluate_risk(answers: QuizAnswers):
    """
    Accept 15 quiz answers, compute the risk profile,
    call Gemini for a personalised plan, and return everything.

    Response shape (JSON):
    {
        "score": 38,
        "risk_tier": "Aggressive",
        "flags": ["no_insurance", "high_debt"],
        "plan": {
            "quick_take": "Vannakam, my dear chief! ...",
            "financial_matrix": [...],
            "tactical_directives": [...],
            "asset_allocation": [...],
            "sip_note": "...",
            "roadmap_1_year": [...],
            "roadmap_3_year": [...],
            "risk_warnings": [...],
            "executive_summary": [...],
            "closing_counsel": "..."
        }
    }
    """

    # 1. Run the risk engine
    result = evaluate(answers)

    # 2. Generate the AI financial plan (structured JSON)
    risk_data = {
        "score": result.score,
        "risk_tier": result.risk_tier,
        "flags": result.flags,
    }
    user_answers = answers.model_dump()

    try:
        plan = await generate_financial_plan(risk_data, user_answers)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Gemini API error: {exc}",
        )

    # 3. Return combined response with structured plan
    return {
        "score": result.score,
        "risk_tier": result.risk_tier,
        "flags": result.flags,
        "plan": plan,
    }


@app.post("/api/summarize")
async def summarize(req: SummarizeRequest):
    """
    AI Filtering Agent — condense a detailed plan into a short summary.

    Request:  { "plan": "...full markdown or JSON text..." }
    Response: { "short_plan": "...condensed markdown..." }
    """
    cleaned_plan = req.plan.strip()
    if not cleaned_plan:
        raise HTTPException(status_code=422, detail="Plan text cannot be blank.")

    try:
        short = await summarize_plan(cleaned_plan)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Summarizer API error: {exc}",
        )
    return {"short_plan": short}
