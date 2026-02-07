# Architecture Reference

## Frontend (Docusaurus 3)

### Key Dependencies
- `@docusaurus/preset-classic` — docs, blog (disabled), theme
- React 18 with TypeScript strict mode
- `marked` — renders markdown responses from agents into HTML
- Infima CSS framework (built into Docusaurus)
- **ChatKit SDK** — required per hackathon rules for chatbot (migration pending)

### Component Hierarchy
```
Root.tsx (theme swizzle)
├── AuthProvider (context: user, signIn, signUp, signOut, showAuthModal)
├── ChatBot (floating FAB + panel, RAG chat) → will be replaced by ChatKit SDK
├── AuthModal (sign in/up form with background fields)
└── children (Docusaurus app)
    └── DocItem (theme swizzle)
        └── ChapterActions (Personalize + Translate buttons)
            └── Original DocItem content
```

### Theme Swizzles
| File | Wraps | Purpose |
|------|-------|---------|
| `src/theme/Root.tsx` | App root | Global providers (Auth, ChatBot, AuthModal) |
| `src/theme/DocItem/index.tsx` | `@theme-original/DocItem` | Inject ChapterActions before content |
| `src/theme/Navbar/Content/index.tsx` | `@theme-original/Navbar/Content` | Add auth button to navbar |

### CSS Architecture
Single file: `src/css/custom.css`
- CSS custom properties for theming (light/dark via `[data-theme='dark']`)
- `.chatbot-*` classes for floating chat widget
- `.auth-modal-*` classes for auth dialog
- `.chapter-action-btn` for Personalize/Translate buttons
- `.translated-content` with RTL direction + Nastaliq font

### Selected Text Capture
`ChatBot` captures page selections via a `mouseup` listener on `document`:
```typescript
// Stored in state on mouseup (outside chatbot panel)
const [selectedText, setSelectedText] = useState('');
useEffect(() => {
  const handleMouseUp = (e: MouseEvent) => {
    if (panelRef.current?.contains(e.target as Node)) return;
    const text = window.getSelection()?.toString().trim() || '';
    if (text.length > 0) setSelectedText(text.slice(0, 500));
  };
  document.addEventListener('mouseup', handleMouseUp);
  return () => document.removeEventListener('mouseup', handleMouseUp);
}, []);
// Sent as `selected_text` in POST /api/v1/chat, cleared after send
```
A badge above the input shows captured text with a dismiss button.

### Chapter Content Extraction
`ChapterActions` gets page content via:
```typescript
const article = document.querySelector('article');
const content = article?.textContent || '';
// Truncated to 4000 chars before sending to API
```

---

## Backend (FastAPI)

### Directory Structure
```
backend/
├── app/
│   ├── main.py          FastAPI app, CORS, router includes
│   ├── config.py        Environment variables, model constants
│   ├── api/routes/
│   │   ├── chat.py      POST /api/v1/chat, POST /api/v1/chat/stream
│   │   ├── personalize.py  POST /api/v1/personalize
│   │   └── translate.py    POST /api/v1/translate
│   ├── agents/
│   │   ├── rag_agent.py       RAG agent with search_book tool
│   │   ├── personalize_agent.py  Content adaptation agent
│   │   └── translate_agent.py    Urdu translation agent
│   ├── rag/
│   │   ├── embeddings.py   OpenAI text-embedding-3-small wrapper
│   │   ├── retriever.py    Qdrant search with optional chapter filter
│   │   └── ingest.py       MDX parsing, H2 chunking, batch upsert
│   └── db/                 (Reserved for future Postgres integration)
├── scripts/
│   └── ingest_book.py     CLI entry point for RAG ingestion
├── pyproject.toml
└── vercel.json
```

### CORS Configuration
Allows: `localhost:3000`, `harisrehman155.github.io`, env `FRONTEND_URL`

### Model Configuration
| Constant | Value |
|----------|-------|
| `EMBEDDING_MODEL` | `text-embedding-3-small` |
| `EMBEDDING_DIMENSIONS` | 1536 |
| `CHAT_MODEL` | `gpt-4o-mini` |
| `QDRANT_COLLECTION` | `textbook_chapters` |

---

## Auth Server (Express)

### Database Schema (Neon Postgres)
```sql
users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  name VARCHAR(255),
  software_background VARCHAR(50) DEFAULT 'beginner',
  hardware_background VARCHAR(50) DEFAULT 'beginner',
  created_at TIMESTAMPTZ DEFAULT NOW()
)

sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  token VARCHAR(255) UNIQUE NOT NULL,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
)
```

### Password Hashing
Uses Node.js `crypto.scryptSync` with random 16-byte salt.
Format: `salt:hash` (both hex-encoded).

### Session Tokens
- Generated via `crypto.randomBytes(32).toString('hex')`
- 30-day expiry
- Stored in `sessions` table
- Sent as `Bearer` token in `Authorization` header

### Background Field Values
| Field | Options |
|-------|---------|
| `software_background` | `beginner`, `intermediate`, `advanced` |
| `hardware_background` | `beginner`, `intermediate`, `advanced` |

### Cost Logging Pattern
All agents and embeddings log token usage and estimated cost:
```python
import logging
logger = logging.getLogger("textbook.<agent_name>")
INPUT_COST_PER_M = 0.15   # gpt-4o-mini
OUTPUT_COST_PER_M = 0.60
EMBEDDING_COST_PER_M = 0.02  # text-embedding-3-small

# After Runner.run():
usage = result.raw_responses[-1].usage
input_cost = (usage.input_tokens / 1_000_000) * INPUT_COST_PER_M
output_cost = (usage.output_tokens / 1_000_000) * OUTPUT_COST_PER_M
logger.info(f"[AGENT] tokens: {usage.input_tokens} in / {usage.output_tokens} out | cost: ${input_cost + output_cost:.6f}")
```

---

## Data Flow Diagrams

### Chat Flow
```
User types question → ChatBot.tsx → POST /api/v1/chat
→ Construct prompt (include selected_text if any)
→ Runner.run(rag_agent, input=prompt)
→ Agent calls search_book tool → Qdrant similarity search → top-5 chunks
→ Agent generates answer citing sources
→ Return { response: string }
→ Display in chat panel
```

### Personalization Flow
```
User clicks "Personalize" → ChapterActions.tsx
→ Check auth (show modal if not logged in)
→ Extract article text via DOM (truncate to 4000 chars)
→ POST /api/v1/personalize { chapter_content, software_background, hardware_background }
→ Runner.run(personalize_agent, input=prompt)
→ Return { personalized_content: string }
→ Render in blue-bordered container with "Personalized" badge
```

### Translation Flow
```
User clicks "Translate to Urdu" → ChapterActions.tsx
→ Check auth (show modal if not logged in)
→ Extract article text via DOM (truncate to 4000 chars)
→ POST /api/v1/translate { chapter_content }
→ Runner.run(translate_agent, input=prompt)
→ Return { translated_content: string }
→ Render in RTL container with Nastaliq font
```
