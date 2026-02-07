# Hackathon I: Physical AI & Humanoid Robotics Textbook

## Architecture
- frontend/ → Docusaurus 3, React 18, TypeScript, MDX
- backend/  → FastAPI, OpenAI Agents SDK, Qdrant for RAG
- auth/     → Better Auth (TypeScript)

## Key Tech: Neon Postgres | Qdrant Cloud | OpenAI API | Better Auth

## Dev Commands
- Frontend: cd frontend && npm start (port 3000)
- Backend:  cd backend && source .venv/bin/activate && fastapi dev app/main.py (port 8000)
- Auth:     cd auth && npx tsx auth.ts (port 3001)
- Ingest:   cd backend && python scripts/ingest_book.py

## Python: Use uv for all package management (not pip)
- Create venv: uv venv
- Install deps: uv pip install -r requirements.txt
- Add package: uv pip install <package>

## Env Vars (.env at project root)
OPENAI_API_KEY, NEON_DATABASE_URL, QDRANT_URL, QDRANT_API_KEY, BETTER_AUTH_SECRET

## Conventions
- Python: async/await, REST /api/v1/ prefix, SSE streaming for chat
- TypeScript: strict mode, functional components, hooks
- MDX: standard chapter template with frontmatter
- Commits: conventional (feat:, fix:, docs:, chore:)
