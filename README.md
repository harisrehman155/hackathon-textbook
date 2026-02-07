# Physical AI & Humanoid Robotics Textbook

An AI-native textbook for the Physical AI & Humanoid Robotics course, built with Docusaurus, featuring an embedded RAG chatbot, content personalization, and Urdu translation.

## Live Demo

- **Book:** [harisrehman155.github.io/hackathon-textbook](https://harisrehman155.github.io/hackathon-textbook/)
- **Backend API:** Deployed on Vercel
- **Auth Server:** Deployed on Vercel

## Features

- **13 Chapters** across 4 modules covering ROS 2, Gazebo, NVIDIA Isaac, and VLA
- **RAG Chatbot** - Ask questions about the textbook content, powered by OpenAI Agents SDK + Qdrant
- **Selected Text Q&A** - Highlight text on any page, then ask the chatbot about it (captured via mouseup listener)
- **Authentication** - Sign up/sign in with software & hardware background profiling
- **Content Personalization** - Adapt chapter content to your experience level
- **Urdu Translation** - Translate chapters to Urdu (preserves code & technical terms)
- **Cost Logging** - All agents and embeddings log token usage and estimated cost
- **4 Custom Claude Code Skills** - Reusable intelligence for book writing, RAG ingestion, content AI, and project dev

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Docusaurus 3, React 18, TypeScript, `marked` |
| Backend | FastAPI, OpenAI Agents SDK, Qdrant |
| Auth | Express.js, Neon Postgres |
| Vector DB | Qdrant Cloud (text-embedding-3-small, 1536d) |
| Database | Neon Serverless Postgres |
| AI Models | GPT-4o-mini (chat/personalize/translate), text-embedding-3-small |
| Deployment | GitHub Pages (frontend), Vercel (backend + auth) |

## Quick Start

### Prerequisites
- Node.js 20+
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (Python package manager)

### Setup

```bash
# Clone
git clone https://github.com/harisrehman155/hackathon-textbook.git
cd hackathon-textbook

# Copy env and fill in your keys
cp .env.example .env

# Frontend
cd frontend && npm install && npm start

# Backend (new terminal)
cd backend && uv sync && uv run fastapi dev app/main.py

# Auth server (new terminal)
cd auth && npm install && npm run dev

# Ingest book content into Qdrant
cd backend && uv run python scripts/ingest_book.py
```

### Environment Variables

```
OPENAI_API_KEY=       # OpenAI API key (agents + embeddings)
NEON_DATABASE_URL=    # Neon Postgres connection string
QDRANT_URL=           # Qdrant Cloud cluster URL
QDRANT_API_KEY=       # Qdrant Cloud API key
FRONTEND_URL=         # Frontend URL for CORS (default: http://localhost:3000)
```

## Project Structure

```
hackathon_book/
├── frontend/          # Docusaurus 3 site with 13 chapters
│   ├── docs/          # MDX chapters across 4 modules
│   ├── src/theme/     # Swizzled: Root.tsx, DocItem, Navbar/Content
│   └── src/components/ # ChatBot, AuthProvider, ChapterActions
├── backend/           # FastAPI with RAG chatbot + personalization + translation
│   ├── app/agents/    # RAG, Personalize, Translate agents (with cost logging)
│   ├── app/rag/       # Embeddings, Retriever, Ingest pipeline
│   └── app/api/routes/ # /chat, /personalize, /translate
├── auth/              # Express.js auth server with Neon Postgres
└── .claude/skills/    # 4 custom Claude Code skills
```

## Architecture

```
User → Docusaurus (GitHub Pages)
         ├── ChatBot → POST /api/v1/chat → RAG Agent → Qdrant search → GPT-4o-mini
         ├── Personalize → POST /api/v1/personalize → Personalize Agent → GPT-4o-mini
         ├── Translate → POST /api/v1/translate → Translate Agent → GPT-4o-mini
         └── Auth → POST /api/auth/signup|signin → Express → Neon Postgres
```

## License

MIT
