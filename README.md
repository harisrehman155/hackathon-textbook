# Physical AI & Humanoid Robotics Textbook

An AI-native interactive textbook for teaching **Physical AI & Humanoid Robotics**, built for the [Panaversity](https://panaversity.org) Hackathon I. This project features a 13-chapter course covering ROS 2, Gazebo simulation, NVIDIA Isaac, and Vision-Language-Action models, with an embedded RAG chatbot, content personalization, and Urdu translation — all powered by AI agents.

## Demo Video

https://github.com/user-attachments/assets/demo

> **Note:** The demo video is available in the repository root: [`Physical AI & Humanoid Robotics - 8 February 2026.mp4`](./Physical%20AI%20%26%20Humanoid%20Robotics%20-%208%20February%202026.mp4)

## Live Demo

- **Book:** [harisrehman155.github.io/hackathon-textbook](https://harisrehman155.github.io/hackathon-textbook/)
- **Backend API:** Deployed on Vercel
- **Auth Server:** Deployed on Vercel

## About the Hackathon

This project was built for **Hackathon I** organized by Panaversity — an initiative focused on teaching cutting-edge AI courses. The hackathon challenge was to create a textbook for teaching a **Physical AI & Humanoid Robotics** course using AI-native tools (Claude Code + Spec-Kit Plus), with an integrated RAG chatbot, authentication, content personalization, and translation.

## Features

### Core (100 Points)
- **AI-Driven Book Creation** — 13 chapters written using Claude Code with 4 custom Agent Skills, deployed on GitHub Pages via Docusaurus 3
- **Integrated RAG Chatbot** — Ask questions about the textbook content, powered by OpenAI Agents SDK + **Qdrant Cloud** for vector search + FastAPI backend
- **Selected Text Q&A** — Highlight any text on a page, then ask the chatbot about it (captured via `mouseup` listener)

### Bonus: Claude Code Skills (+50 Points)
- **4 Custom Agent Skills** built as reusable intelligence for Claude Code:
  - `physical-ai-textbook` — Project development guide covering the full monorepo
  - `docusaurus-book-writer` — Writes standardized MDX chapters with frontmatter
  - `textbook-rag-ingestor` — Ingests MDX content into Qdrant for RAG
  - `chapter-content-ai` — Personalizes and translates chapter content via agents

### Bonus: Authentication (+50 Points)
- **Sign Up / Sign In** with software & hardware background profiling at registration
- User background data (programming experience, hardware setup) stored in Neon Postgres
- Session-based auth with Express.js backend

### Bonus: Content Personalization (+50 Points)
- **Personalize button** at the start of each chapter adapts content to the user's experience level
- Uses the user's software/hardware background from signup to tailor explanations
- Powered by GPT-4o-mini via OpenAI Agents SDK

### Bonus: Urdu Translation (+50 Points)
- **Translate to Urdu button** at the start of each chapter
- Preserves code blocks, technical terms, and formatting
- Powered by GPT-4o-mini via OpenAI Agents SDK

## Course Content

The textbook covers a complete quarter on **Physical AI & Humanoid Robotics** — bridging the gap between digital AI and embodied intelligence.

### Module 1: The Robotic Nervous System (ROS 2)
| Week | Chapter |
|------|---------|
| 1 | Introduction to Physical AI & Embodied Intelligence |
| 2 | Sensor Systems — LIDAR, Cameras, IMUs, Force/Torque Sensors |
| 3 | ROS 2 Fundamentals — Nodes, Topics, Services, Actions |
| 4 | ROS 2 Communication Patterns |
| 5 | Building ROS 2 Packages with Python |

### Module 2: The Digital Twin (Gazebo & Unity)
| Week | Chapter |
|------|---------|
| 6 | Gazebo Simulation Environment |
| 7 | URDF, SDF Formats & Sensor Simulation |

### Module 3: The AI-Robot Brain (NVIDIA Isaac)
| Week | Chapter |
|------|---------|
| 8 | NVIDIA Isaac Sim — Photorealistic Simulation |
| 9 | Isaac ROS — Hardware-Accelerated VSLAM & Navigation |
| 10 | Sim-to-Real Transfer Techniques |

### Module 4: Vision-Language-Action (VLA)
| Week | Chapter |
|------|---------|
| 11 | Humanoid Kinematics & Dynamics |
| 12 | Human-Robot Interaction Design |
| 13 | Conversational Robotics — GPT + Speech + Vision |

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Docusaurus 3, React 18, TypeScript, `marked` |
| Backend | FastAPI, OpenAI Agents SDK, SSE streaming |
| Auth | Express.js, Neon Serverless Postgres |
| Vector DB | **Qdrant Cloud** (text-embedding-3-small, 1536 dimensions) |
| Database | Neon Serverless Postgres |
| AI Models | GPT-4o-mini (chat, personalize, translate), text-embedding-3-small (embeddings) |
| Deployment | GitHub Pages (frontend), Vercel (backend + auth) |
| Dev Tools | Claude Code, uv (Python), npm |

## Architecture

```
User -> Docusaurus (GitHub Pages)
          |
          +-- ChatBot --> POST /api/v1/chat --> RAG Agent --> Qdrant vector search --> GPT-4o-mini
          |
          +-- Personalize --> POST /api/v1/personalize --> Personalize Agent --> GPT-4o-mini
          |
          +-- Translate --> POST /api/v1/translate --> Translate Agent --> GPT-4o-mini
          |
          +-- Auth --> POST /api/auth/signup|signin --> Express.js --> Neon Postgres
```

### RAG Pipeline (Qdrant)

```
MDX Chapters --> Chunk by H2 headers --> text-embedding-3-small --> Qdrant Cloud
                                                                       |
User Question --> Embed query --> Qdrant similarity search --> Top-K chunks --> GPT-4o-mini --> Answer
```

The RAG system uses **Qdrant Cloud** as the vector database. Book content is chunked by H2 headers from each MDX chapter, embedded using OpenAI's `text-embedding-3-small` model (1536 dimensions), and stored in Qdrant. At query time, the user's question is embedded and matched against stored chunks via cosine similarity, with the top relevant chunks fed as context to GPT-4o-mini for answer generation.

## Project Structure

```
hackathon_book/
├── frontend/                  # Docusaurus 3 site
│   ├── docs/                  # 13 MDX chapters across 4 modules
│   │   ├── module-01-ros2/        # Weeks 1-5: ROS 2 fundamentals
│   │   ├── module-02-simulation/  # Weeks 6-7: Gazebo & Unity
│   │   ├── module-03-nvidia-isaac/# Weeks 8-10: NVIDIA Isaac
│   │   └── module-04-vla/         # Weeks 11-13: VLA & conversational robotics
│   ├── src/
│   │   ├── components/        # ChatBot, AuthProvider, ChapterActions
│   │   └── theme/             # Swizzled: Root.tsx, DocItem, Navbar/Content
│   └── docusaurus.config.ts
├── backend/                   # FastAPI backend
│   ├── app/
│   │   ├── agents/            # RAG, Personalize, Translate agents (with cost logging)
│   │   ├── rag/               # Embeddings, Retriever, Qdrant ingest pipeline
│   │   └── api/routes/        # /chat, /personalize, /translate endpoints
│   └── scripts/
│       └── ingest_book.py     # Ingest MDX chapters into Qdrant
├── auth/                      # Express.js auth server
│   └── auth.ts                # Signup/signin with Neon Postgres
├── .claude/skills/            # 4 custom Claude Code Agent Skills
│   ├── physical-ai-textbook/
│   ├── docusaurus-book-writer/
│   ├── textbook-rag-ingestor/
│   └── chapter-content-ai/
└── .env.example               # Environment variables template
```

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

## How It Works

### RAG Chatbot
The chatbot uses a **Retrieval-Augmented Generation** pipeline. Book content is chunked by H2 sections, embedded with `text-embedding-3-small`, and stored in **Qdrant Cloud**. When a user asks a question, the system retrieves the most relevant chunks via vector similarity search and passes them as context to GPT-4o-mini for concise, accurate answers. Users can also highlight text on any page to ask context-specific questions.

### Content Personalization
Logged-in users can press the **Personalize** button on any chapter. The system sends the chapter content along with the user's software/hardware background (collected at signup) to a Personalize Agent, which adapts the technical depth and examples to match the reader's experience level.

### Urdu Translation
Logged-in users can press the **Translate to Urdu** button on any chapter. A dedicated Translate Agent converts the content to Urdu while preserving all code blocks, technical terminology, and formatting structure.

### Cost Logging
All three AI agents (Chat, Personalize, Translate) and the embedding pipeline log token usage and estimated cost after every request, using GPT-4o-mini pricing ($0.15/1M input tokens, $0.60/1M output tokens) and embedding pricing ($0.02/1M tokens).

## Claude Code Agent Skills

This project includes **4 custom Claude Code skills** that encode reusable intelligence for AI-assisted development:

| Skill | Purpose |
|-------|---------|
| `physical-ai-textbook` | Full project development guide — architecture, dev commands, conventions |
| `docusaurus-book-writer` | Writes standardized MDX chapters with proper frontmatter and structure |
| `textbook-rag-ingestor` | Ingests and chunks MDX content into Qdrant for the RAG pipeline |
| `chapter-content-ai` | Personalizes and translates chapter content using OpenAI Agents |

These skills allow Claude Code to act as a domain-expert co-developer, writing chapters, ingesting content, and building AI features with project-specific knowledge.

## Learning Outcomes

By studying this textbook, readers will:

- Understand Physical AI principles and embodied intelligence
- Master ROS 2 (Robot Operating System) for robotic control
- Simulate robots with Gazebo and Unity
- Develop with the NVIDIA Isaac AI robot platform
- Design humanoid robots for natural human interactions
- Integrate GPT models for conversational robotics
- Build Vision-Language-Action (VLA) pipelines for voice-to-action control

## License

MIT
