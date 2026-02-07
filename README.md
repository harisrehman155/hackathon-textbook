# Physical AI & Humanoid Robotics Textbook

An AI-native textbook for the Physical AI & Humanoid Robotics course, built with Docusaurus, featuring an embedded RAG chatbot, content personalization, and Urdu translation.

## Features

- **13 Chapters** across 4 modules covering ROS 2, Gazebo, NVIDIA Isaac, and VLA
- **RAG Chatbot** - Ask questions about the textbook content, powered by OpenAI + Qdrant
- **Selected Text Q&A** - Select text and ask the chatbot about it
- **Authentication** - Sign up/sign in with software & hardware background profiling
- **Content Personalization** - Adapt chapter content to your experience level
- **Urdu Translation** - Translate chapters to Urdu (preserves code & technical terms)
- **3 Custom Claude Code Skills** - Reusable intelligence for book writing, RAG ingestion, and content AI

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Docusaurus 3, React 18, TypeScript |
| Backend | FastAPI, OpenAI Agents SDK, Qdrant |
| Auth | Express.js, Neon Postgres |
| Vector DB | Qdrant Cloud |
| Database | Neon Serverless Postgres |
| AI Models | OpenAI GPT-4o-mini, text-embedding-3-small |
| Deployment | GitHub Pages (frontend), Vercel (backend) |

## Quick Start

### Prerequisites
- Node.js 20+
- Python 3.11+
- uv (Python package manager)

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
cd backend && uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
fastapi dev app/main.py

# Auth server (new terminal)
cd auth && npm install && npm run dev

# Ingest book content into Qdrant
cd backend && python scripts/ingest_book.py
```

## Project Structure

```
hackathon_book/
├── frontend/          # Docusaurus 3 site with 13 chapters
├── backend/           # FastAPI with RAG chatbot + personalization + translation
├── auth/              # Express.js auth server with Neon Postgres
└── .claude/skills/    # 3 custom Claude Code skills
```

## License

MIT
