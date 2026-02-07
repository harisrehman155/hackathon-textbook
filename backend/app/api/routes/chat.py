from fastapi import APIRouter
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from agents import Agent, Runner, function_tool
from app.rag.retriever import search_textbook
from app.config import CHAT_MODEL
import json
import logging

logger = logging.getLogger("textbook.chat")

# Pricing per 1M tokens (gpt-4o-mini)
INPUT_COST_PER_M = 0.15
OUTPUT_COST_PER_M = 0.60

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
    instructions="""You are a concise teaching assistant for the Physical AI & Humanoid Robotics textbook.

Rules:
- Always search the textbook first using the search_book tool
- Keep answers SHORT: 3-5 sentences for conceptual questions, minimal necessary code for how-to questions
- Use bullet points, not paragraphs
- Only include code if the user asks "how to" — skip code for conceptual/what/why questions
- Cite the chapter at the end in one line, e.g. "(Week 6: Gazebo Simulation)"
- If outside textbook scope, say so in one sentence
- Do NOT repeat the question back or add filler like "Great question!" """,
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

    usage = result.raw_responses[-1].usage if result.raw_responses else None
    if usage:
        input_cost = (usage.input_tokens / 1_000_000) * INPUT_COST_PER_M
        output_cost = (usage.output_tokens / 1_000_000) * OUTPUT_COST_PER_M
        logger.info(
            f"[CHAT] tokens: {usage.input_tokens} in / {usage.output_tokens} out | "
            f"cost: ${input_cost:.6f} + ${output_cost:.6f} = ${input_cost + output_cost:.6f}"
        )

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

        usage = result.raw_responses[-1].usage if result.raw_responses else None
        if usage:
            input_cost = (usage.input_tokens / 1_000_000) * INPUT_COST_PER_M
            output_cost = (usage.output_tokens / 1_000_000) * OUTPUT_COST_PER_M
            logger.info(
                f"[STREAM] tokens: {usage.input_tokens} in / {usage.output_tokens} out | "
                f"cost: ${input_cost:.6f} + ${output_cost:.6f} = ${input_cost + output_cost:.6f}"
            )

        # Send the complete response as chunks for SSE
        text = result.final_output
        chunk_size = 20
        for i in range(0, len(text), chunk_size):
            chunk = text[i : i + chunk_size]
            yield {"event": "message", "data": json.dumps({"content": chunk})}

        yield {"event": "done", "data": json.dumps({"finished": True})}

    return EventSourceResponse(event_generator())
