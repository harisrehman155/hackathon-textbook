import logging
from agents import Agent, Runner
from app.config import CHAT_MODEL

logger = logging.getLogger("textbook.personalize")
INPUT_COST_PER_M = 0.15
OUTPUT_COST_PER_M = 0.60


personalize_agent = Agent(
    name="Content Personalizer",
    model=CHAT_MODEL,
    instructions="""You are a content personalization agent for the Physical AI & Humanoid Robotics textbook.

Your role is to adapt chapter content based on the user's background:
- software_background: Their programming and software experience level
- hardware_background: Their hardware/electronics/robotics experience level

Personalization rules:
- For BEGINNERS (little/no background): Add simpler explanations, real-world analogies, define technical terms, suggest prerequisite resources
- For INTERMEDIATE users: Keep the content similar but add practical tips and common pitfalls
- For ADVANCED users: Add deeper technical details, research paper references, optimization techniques, and advanced challenges

You will receive the original chapter content and user background. Return the personalized version.
Keep the same markdown formatting. Do not remove any content - only adapt, expand, or simplify explanations.
Keep all code examples but add more comments for beginners or more advanced variations for experts.""",
)


async def personalize_content(
    chapter_content: str,
    software_background: str,
    hardware_background: str,
) -> str:
    """Personalize chapter content based on user background."""
    prompt = (
        f"User's software background: {software_background}\n"
        f"User's hardware background: {hardware_background}\n\n"
        f"Please personalize the following chapter content for this user:\n\n"
        f"{chapter_content}"
    )

    result = await Runner.run(personalize_agent, input=prompt)

    usage = result.raw_responses[-1].usage if result.raw_responses else None
    if usage:
        input_cost = (usage.input_tokens / 1_000_000) * INPUT_COST_PER_M
        output_cost = (usage.output_tokens / 1_000_000) * OUTPUT_COST_PER_M
        logger.info(
            f"[PERSONALIZE] tokens: {usage.input_tokens} in / {usage.output_tokens} out | "
            f"cost: ${input_cost:.6f} + ${output_cost:.6f} = ${input_cost + output_cost:.6f}"
        )

    return result.final_output
