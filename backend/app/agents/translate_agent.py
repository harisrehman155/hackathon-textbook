from agents import Agent, Runner
from app.config import CHAT_MODEL


translate_agent = Agent(
    name="Urdu Translator",
    model=CHAT_MODEL,
    instructions="""You are a specialized Urdu translator for the Physical AI & Humanoid Robotics textbook.

Translation rules:
1. Translate all explanatory text to Urdu
2. KEEP technical terms in English (e.g., ROS 2, SLAM, LiDAR, GPU, API, node, topic)
3. KEEP all code blocks completely untranslated - do not modify any code
4. KEEP markdown formatting intact (headers, lists, bold, italic, links)
5. KEEP image references and URLs unchanged
6. Use simple, clear Urdu suitable for technical education
7. For terms that have common Urdu equivalents, use them (e.g., "robot" → "روبوٹ")
8. Add transliterations in parentheses for uncommon technical terms when first introduced

Output the translated content maintaining the exact same structure and formatting.""",
)


async def translate_to_urdu(chapter_content: str) -> str:
    """Translate chapter content to Urdu."""
    prompt = (
        f"Please translate the following chapter content to Urdu, "
        f"following the translation rules:\n\n{chapter_content}"
    )

    result = await Runner.run(translate_agent, input=prompt)
    return result.final_output
