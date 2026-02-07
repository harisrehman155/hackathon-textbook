# Chapter Content AI

## Description
A specialized skill for AI-powered content personalization and Urdu translation of textbook chapters. Uses OpenAI Agents SDK to adapt chapter content based on user skill level and translate educational content to Urdu while preserving technical terms and code blocks.

## When to Use
- When implementing or modifying the personalization agent
- When implementing or modifying the Urdu translation agent
- When debugging personalization or translation quality
- When adding new content adaptation strategies

## Personalization Agent

### Architecture
Uses OpenAI Agents SDK (`openai-agents`) with a single agent pattern:

```python
from agents import Agent, Runner

personalize_agent = Agent(
    name="Content Personalizer",
    model="gpt-4o-mini",
    instructions="...",  # See prompt template below
)

result = await Runner.run(personalize_agent, input=prompt)
# Cost logging (all agents log tokens + cost)
usage = result.raw_responses[-1].usage
logger.info(f"[PERSONALIZE] tokens: {usage.input_tokens} in / {usage.output_tokens} out | cost: ...")
personalized_text = result.final_output
```

### Prompt Template
The agent receives:
1. User's `software_background` (beginner/intermediate/advanced)
2. User's `hardware_background` (beginner/intermediate/advanced)
3. Original chapter content (first 4000 chars to stay within token limits)

### Personalization Rules by Level

**Beginners** (little/no background):
- Add real-world analogies before technical explanations
- Define technical jargon inline (e.g., "SLAM (mapping while moving)")
- Add "Why this matters" sections
- Suggest prerequisite topics to review
- Simplify code examples with more comments

**Intermediate** (comfortable with basics):
- Keep content similar to original
- Add practical tips and common pitfalls
- Include "Pro tip" callouts
- Reference related concepts from other chapters

**Advanced** (professional experience):
- Add deeper technical details
- Reference research papers and advanced techniques
- Include performance optimization tips
- Suggest advanced challenges and extensions

## Translation Agent

### Architecture
Same pattern as personalization, single OpenAI agent:

```python
translate_agent = Agent(
    name="Urdu Translator",
    model="gpt-4o-mini",
    instructions="...",  # See translation rules below
)
```

### Translation Rules

1. **Translate**: All explanatory text to Urdu
2. **Keep in English**: Technical terms (ROS 2, SLAM, LiDAR, GPU, API, node, topic)
3. **Keep untouched**: All code blocks — do not modify any code
4. **Preserve**: Markdown formatting (headers, lists, bold, italic, links)
5. **Keep**: Image references and URLs unchanged
6. **Style**: Simple, clear Urdu suitable for technical education
7. **Common translations**: "robot" → "روبوٹ", "computer" → "کمپیوٹر"
8. **First use**: Add transliterations in parentheses for uncommon terms

### Output Format
The translated content maintains:
- Same markdown structure as input
- RTL (right-to-left) text direction for Urdu
- LTR code blocks within RTL content
- English technical terms inline within Urdu text

## API Endpoints

### POST /api/v1/personalize
```json
{
  "chapter_content": "string (max ~4000 chars)",
  "software_background": "beginner|intermediate|advanced",
  "hardware_background": "beginner|intermediate|advanced"
}
```
Response: `{ "personalized_content": "string" }`

### POST /api/v1/translate
```json
{
  "chapter_content": "string (max ~4000 chars)"
}
```
Response: `{ "translated_content": "string" }`

## Frontend Integration

Buttons are injected at the top of every chapter via DocItem swizzle:
- **Personalize for Me** — requires authentication, sends chapter text + user background
- **Translate to Urdu** — requires authentication, sends chapter text
- Both show loading states and render results in styled containers
- Personalized content uses a blue-bordered container with "Personalized" badge
- Translated content uses RTL layout with Nastaliq font family
- Agent responses rendered as HTML via `marked.parse()` + `dangerouslySetInnerHTML`

## Quality Considerations

- Content is truncated to 4000 chars to prevent token overflow
- Loading states prevent duplicate requests
- Error handling with user-friendly messages
- Close buttons on result containers to dismiss
- Results are ephemeral (not persisted) — regenerated each time
