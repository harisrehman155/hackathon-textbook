from fastapi import APIRouter
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from agents import Agent, Runner, function_tool
from app.rag.retriever import search_textbook
from app.config import CHAT_MODEL
import json

router = APIRouter(prefix="/api/v1", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    selected_text: str = ""
    chapter: str = ""


class ChatResponse(BaseModel):
    response: str
    sources: list[dict] = []


@function_tool
async def search_book(query: str, chapter: str = "") -> str:
    """Search the Physical AI & Humanoid Robotics textbook for relevant content.

    Args:
        query: The search query about robotics, ROS 2, Isaac, or related topics.
        chapter: Optional chapter title to filter results.
    """
    chapter_filter = chapter if chapter else None
    results = await search_textbook(query, top_k=5, chapter_filter=chapter_filter)

    if not results:
        return "No relevant content found in the textbook."

    formatted = []
    for r in results:
        formatted.append(
            f"[{r['module']} - {r['chapter']}]\n"
            f"Section: {r['section']}\n"
            f"{r['content']}\n"
        )
    return "\n---\n".join(formatted)


rag_agent = Agent(
    name="Textbook Assistant",
    model=CHAT_MODEL,
    instructions="""You are a helpful teaching assistant for the Physical AI & Humanoid Robotics textbook.

Your role:
- Answer questions about the textbook content using the search_book tool
- Always search the textbook before answering to ground your responses in the actual content
- Cite which chapter/section your answer comes from
- If the user provides selected text, focus your answer on that specific content
- Be educational and clear in your explanations
- If a question is outside the textbook scope, say so honestly

Always use the search_book tool to find relevant content before responding.""",
    tools=[search_book],
)


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Non-streaming chat endpoint."""
    prompt = request.message
    if request.selected_text:
        prompt = (
            f"The user selected this text from the textbook:\n\n"
            f'"{request.selected_text}"\n\n'
            f"Their question: {request.message}"
        )

    result = await Runner.run(rag_agent, input=prompt)
    return ChatResponse(response=result.final_output, sources=[])


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """SSE streaming chat endpoint."""

    async def event_generator():
        prompt = request.message
        if request.selected_text:
            prompt = (
                f"The user selected this text from the textbook:\n\n"
                f'"{request.selected_text}"\n\n'
                f"Their question: {request.message}"
            )

        result = await Runner.run(rag_agent, input=prompt)
        # Send the complete response as chunks for SSE
        text = result.final_output
        chunk_size = 20
        for i in range(0, len(text), chunk_size):
            chunk = text[i : i + chunk_size]
            yield {"event": "message", "data": json.dumps({"content": chunk})}

        yield {"event": "done", "data": json.dumps({"finished": True})}

    return EventSourceResponse(event_generator())
