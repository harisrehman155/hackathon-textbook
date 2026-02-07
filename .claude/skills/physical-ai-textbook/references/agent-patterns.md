# Agent Patterns

## OpenAI Agents SDK Pattern

All agents follow this structure:

```python
from agents import Agent, Runner, function_tool

# 1. Define tools (optional)
@function_tool
async def my_tool(query: str) -> str:
    """Tool description for the agent."""
    # Implementation
    return result

# 2. Create agent
agent = Agent(
    name="Agent Name",
    model="gpt-4o-mini",
    instructions="System prompt here...",
    tools=[my_tool],  # optional
)

# 3. Run agent
result = await Runner.run(agent, input="User message")
response = result.final_output  # string
```

---

## RAG Agent

**File:** `backend/app/agents/rag_agent.py` (also defined in `app/api/routes/chat.py`)

**Tool:** `search_book(query: str, chapter: str = "") -> str`
- Calls `search_textbook()` from `app/rag/retriever.py`
- Returns top-5 chunks formatted as `[Module - Chapter]\nSection: ...\nContent: ...`
- Optional `chapter` param filters by chapter title in Qdrant

**System prompt key points (concise version):**
- Always search before answering
- Keep answers SHORT: 3-5 sentences for conceptual questions
- Use bullet points, not paragraphs
- Only include code if user asks "how to"
- Cite chapter at end in one line, e.g. "(Week 6: Gazebo Simulation)"
- No filler like "Great question!"
- If outside textbook scope, say so in one sentence

**Usage in route (with cost logging):**
```python
result = await Runner.run(rag_agent, input=prompt)
usage = result.raw_responses[-1].usage
logger.info(f"[CHAT] tokens: {usage.input_tokens} in / {usage.output_tokens} out | cost: ...")
return ChatResponse(response=result.final_output)
```

---

## Personalization Agent

**File:** `backend/app/agents/personalize_agent.py`

**No tools** — pure text transformation agent.

**Input format:**
```
User's software background: {software_background}
User's hardware background: {hardware_background}

Please personalize the following chapter content for this user:

{chapter_content}
```

**System prompt key points:**
- Adapt based on beginner/intermediate/advanced levels
- Beginners: analogies, definitions, prerequisites
- Intermediate: tips, pitfalls, related concepts
- Advanced: research refs, optimization, challenges
- Preserve markdown formatting
- Don't remove content, only adapt explanations
- Keep code examples, adjust comment detail

---

## Translation Agent

**File:** `backend/app/agents/translate_agent.py`

**No tools** — pure text transformation agent.

**Input format:**
```
Please translate the following chapter content to Urdu, following the translation rules:

{chapter_content}
```

**System prompt key points:**
- Translate explanatory text to Urdu
- Keep technical terms in English (ROS 2, SLAM, LiDAR, GPU, etc.)
- Keep ALL code blocks untranslated
- Preserve markdown formatting
- Keep URLs and image refs unchanged
- Use simple Urdu for technical education
- Add transliterations for uncommon terms on first use

---

## Adding a New Agent

1. Create `backend/app/agents/new_agent.py`:
```python
from agents import Agent, Runner
from app.config import CHAT_MODEL

new_agent = Agent(
    name="New Agent",
    model=CHAT_MODEL,
    instructions="""...""",
)

async def run_new_agent(input_text: str) -> str:
    result = await Runner.run(new_agent, input=input_text)
    # Always add cost logging
    usage = result.raw_responses[-1].usage if result.raw_responses else None
    if usage:
        input_cost = (usage.input_tokens / 1_000_000) * 0.15
        output_cost = (usage.output_tokens / 1_000_000) * 0.60
        logger.info(f"[NEW] tokens: {usage.input_tokens} in / {usage.output_tokens} out | cost: ${input_cost + output_cost:.6f}")
    return result.final_output
```

2. Create route in `backend/app/api/routes/new_route.py`
3. Include router in `backend/app/main.py`:
```python
from app.api.routes import new_route
app.include_router(new_route.router)
```

---

## Adding a New Tool to RAG Agent

```python
@function_tool
async def new_tool(param: str) -> str:
    """Description of what this tool does.

    Args:
        param: Description of parameter.
    """
    # Implementation
    return result

# Add to agent's tools list
rag_agent = Agent(
    ...
    tools=[search_book, new_tool],
)
```

Tool functions must:
- Be async
- Have docstrings (used by the model to understand the tool)
- Return strings
- Use `@function_tool` decorator
