---
name: physical-ai-textbook
description: |
  Development guide for the Physical AI & Humanoid Robotics hackathon textbook project.
  This skill should be used when working on the textbook monorepo: adding chapters, modifying
  the RAG chatbot, updating auth, building personalization/translation features, or deploying.
  Covers Docusaurus frontend, FastAPI backend, Express auth, and OpenAI Agents SDK patterns.
---

# Physical AI Textbook

Development guide for the Physical AI & Humanoid Robotics hackathon textbook monorepo.

## What This Skill Does

- Guides development across all three services (frontend, backend, auth)
- Provides patterns for writing chapters, RAG ingestion, and AI agents
- Documents the auth flow, personalization, and Urdu translation pipelines
- Covers deployment to GitHub Pages (frontend) and Vercel (backend/auth)

## What This Skill Does NOT Do

- Create the initial project scaffold (already done)
- Manage external service accounts (Neon, Qdrant Cloud, OpenAI)
- Handle CI/CD beyond GitHub Actions deploy workflow

---

## Before Implementation

| Source | Gather |
|--------|--------|
| **Codebase** | Check existing chapters, components, and API routes |
| **Conversation** | User's specific feature request or bug |
| **Skill References** | Architecture, API patterns, agent prompts from `references/` |
| **.env** | Ensure all API keys are configured |

---

## Architecture Overview

```
hackathon_book/
├── frontend/          Docusaurus 3 + React 18 + TypeScript
│   ├── docs/          13 MDX chapters across 4 modules
│   ├── src/theme/     Swizzled: Root.tsx, DocItem, Navbar/Content
│   └── src/components/ ChatBot (→ChatKit), AuthProvider, ChapterActions
├── backend/           FastAPI + OpenAI Agents SDK
│   ├── app/agents/    RAG, Personalize, Translate agents
│   ├── app/rag/       Embeddings, Retriever, Ingest pipeline
│   └── app/api/routes/ /chat, /personalize, /translate
├── auth/              Express + Neon Postgres
│   └── auth.ts        Signup, Signin, Sessions
└── .claude/skills/    4 custom skills
```

### Service Ports
| Service | Port | Command |
|---------|------|---------|
| Frontend | 3000 | `cd frontend && npm start` |
| Backend | 8000 | `cd backend && uv run fastapi dev app/main.py` |
| Auth | 3001 | `cd auth && npm run dev` |

---

## Chapter Writing

### Module Structure (13 chapters)
| Module | Weeks | Directory |
|--------|-------|-----------|
| 1: ROS 2 | 1-5 | `docs/module-01-ros2/` |
| 2: Simulation | 6-7 | `docs/module-02-simulation/` |
| 3: NVIDIA Isaac | 8-10 | `docs/module-03-nvidia-isaac/` |
| 4: VLA | 11-13 | `docs/module-04-vla/` |

### Chapter Template
```markdown
---
sidebar_position: <N>
title: "Week <N>: <Title>"
---
# <Title>
<Intro paragraph>
## <Section with H2 headers>
<Content with code examples>
## Summary
- Key takeaway bullets
```

**Rules**: 500-1000 words, include Python/bash code examples, file named `week-NN-slug.md`.

After adding chapters, update `frontend/sidebars.ts` and re-run ingestion.

---

## RAG Pipeline

### Ingestion Flow
```
MDX files → parse frontmatter → strip JSX → chunk by H2 → embed → upsert to Qdrant
```

Run: `cd backend && uv run python scripts/ingest_book.py`

### Search Flow
```
User query → embed query → Qdrant similarity search → top-5 chunks → RAG agent → response
```

**Key files**: `app/rag/ingest.py`, `app/rag/retriever.py`, `app/rag/embeddings.py`

**Qdrant collection**: `textbook_chapters`, COSINE distance, 1536 dimensions
**Payload filters**: `chapter` (KEYWORD), `module` (KEYWORD)

---

## AI Agents (OpenAI Agents SDK)

All agents use `agents.Agent` + `agents.Runner.run()` pattern with cost logging:

```python
from agents import Agent, Runner, function_tool
import logging

agent = Agent(name="...", model="gpt-4o-mini", instructions="...", tools=[...])
result = await Runner.run(agent, input=prompt)
# Cost logging (all agents)
usage = result.raw_responses[-1].usage
logger.info(f"tokens: {usage.input_tokens} in / {usage.output_tokens} out | cost: ...")
response = result.final_output
```

### Three Agents
| Agent | File | Endpoint | Purpose |
|-------|------|----------|---------|
| RAG | `agents/rag_agent.py` | POST `/api/v1/chat` | Concise answers with textbook search |
| Personalize | `agents/personalize_agent.py` | POST `/api/v1/personalize` | Adapt content by user level |
| Translate | `agents/translate_agent.py` | POST `/api/v1/translate` | Translate to Urdu, preserve code/terms |

---

## Auth Flow

### Signup
```
Frontend AuthModal → POST /api/auth/signup {email, password, name, software_background, hardware_background}
→ Hash password (scrypt) → Insert user → Create session token → Return {user, token}
→ Frontend stores token in localStorage
```

### Session Check
```
Frontend loads → GET /api/auth/session (Bearer token) → Return user or 401
```

### Swizzled Components
- `src/theme/Root.tsx` — wraps app with `AuthProvider` + `ChatBot` + `AuthModal`
- `src/theme/Navbar/Content/index.tsx` — adds Sign In / Sign Out button
- `src/theme/DocItem/index.tsx` — adds `ChapterActions` (Personalize + Translate buttons)

---

## Frontend Rendering
- `marked` library renders markdown responses from agents into HTML
- ChatBot and ChapterActions use `dangerouslySetInnerHTML` + `marked.parse()`
- **ChatKit SDK** is required per hackathon rules — the chatbot must be rebuilt using it

---

## Deployment

### Frontend → GitHub Pages
- Config: `docusaurus.config.ts` → `url`, `baseUrl`, `organizationName`, `projectName`
- Workflow: `.github/workflows/deploy.yml` (triggers on push to main)
- Manual: `cd frontend && npm run deploy`

### Backend → Vercel
- Config: `backend/vercel.json`
- Set env vars in Vercel dashboard (OPENAI_API_KEY, QDRANT_URL, QDRANT_API_KEY)
- Entry point: `app/main.py`

### Auth → Vercel
- Config: `auth/vercel.json`
- Set env vars: NEON_DATABASE_URL, BETTER_AUTH_SECRET, FRONTEND_URL
- Entry point: `api/index.ts`

### Post-Deploy
Update API URLs in frontend components (ChatBot, ChapterActions) from `localhost` to production URLs.

---

## Output Checklist

- [ ] `cd frontend && npm run build` succeeds
- [ ] All 13 chapters accessible via sidebar
- [ ] RAG chatbot answers textbook questions
- [ ] Signup with software/hardware background fields works
- [ ] Signin returns valid session
- [ ] Personalize button adapts content by user level
- [ ] Translate button shows Urdu (code blocks preserved)
- [ ] Deployed to GitHub Pages + Vercel

---

## Reference Files

| File | When to Read |
|------|--------------|
| `references/architecture.md` | Full component details, data flow, database schema |
| `references/api-reference.md` | All API endpoints with request/response schemas |
| `references/agent-patterns.md` | Agent prompts, tool definitions, runner patterns |
