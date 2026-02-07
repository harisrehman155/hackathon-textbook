from agents import Agent, Runner, function_tool
from app.rag.retriever import search_textbook
from app.config import CHAT_MODEL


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


async def run_rag_query(
    user_message: str, selected_text: str = "", chapter: str = ""
) -> str:
    """Run a RAG query and return the response."""
    prompt = user_message
    if selected_text:
        prompt = (
            f"The user selected this text from the textbook:\n\n"
            f'"{selected_text}"\n\n'
            f"Their question: {user_message}"
        )

    result = await Runner.run(rag_agent, input=prompt)
    return result.final_output
