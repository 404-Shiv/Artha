# Contributing to Artha AI

Thank you for contributing to **Artha AI**.

## Project Layout

- `backend/` — FastAPI API (`main.py`), Pydantic schemas and risk scoring (`risk_engine.py`), and LLM persona (`llm_service.py`).
- `frontend/` — React + Vite + Tailwind CSS v4 quiz (`QuestionForm.jsx`) and markdown plan renderer (`PlanDisplay.jsx`).

## Pull Request Workflow

1. Create a branch from `main` (`feat/...`, `fix/...`, `docs/...`).
2. Never commit real API keys or `.env` files — update `.env.example` when adding configuration variables.
3. Verify both backend scoring/API endpoints and frontend quiz flow before opening a PR.
4. Describe changes clearly and note any schema updates.
