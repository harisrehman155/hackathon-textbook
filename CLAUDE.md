# Hackathon I: Physical AI & Humanoid Robotics Textbook

## Architecture
- frontend/ → Docusaurus 3, React 18, TypeScript, MDX
- backend/  → FastAPI, OpenAI Agents SDK, Qdrant for RAG
- auth/     → Express + Neon Postgres (TypeScript)

## Key Tech: Neon Postgres | Qdrant Cloud | OpenAI API | ChatKit SDK

## Dev Commands
- Frontend: cd frontend && npm start (port 3000)
- Backend:  cd backend && uv run fastapi dev app/main.py (port 8000)
- Auth:     cd auth && npx tsx auth.ts (port 3001)
- Ingest:   cd backend && uv run python scripts/ingest_book.py

## Python: Use uv for all package management (not pip)
- Install deps: uv sync (uses pyproject.toml, creates .venv automatically)
- Add package: uv add <package>
- Run commands: uv run <cmd> (no venv activation needed)

## Env Vars (.env at project root)
OPENAI_API_KEY, NEON_DATABASE_URL, QDRANT_URL, QDRANT_API_KEY

## Frontend Notes
- `marked` library for rendering markdown in ChatBot and ChapterActions
- ChatKit SDK required per hackathon rules (chatbot must use it)

## Conventions
- Python: async/await, REST /api/v1/ prefix, SSE streaming for chat
- TypeScript: strict mode, functional components, hooks
- MDX: standard chapter template with frontmatter
- Commits: conventional (feat:, fix:, docs:, chore:)
- Backend agents log token usage and cost after each Runner.run()
