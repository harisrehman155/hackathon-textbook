from fastapi import APIRouter
from pydantic import BaseModel
from app.agents.personalize_agent import personalize_content

router = APIRouter(prefix="/api/v1", tags=["personalize"])


class PersonalizeRequest(BaseModel):
    chapter_content: str
    software_background: str
    hardware_background: str


class PersonalizeResponse(BaseModel):
    personalized_content: str


@router.post("/personalize", response_model=PersonalizeResponse)
async def personalize(request: PersonalizeRequest):
    """Personalize chapter content based on user background."""
    result = await personalize_content(
        chapter_content=request.chapter_content,
        software_background=request.software_background,
        hardware_background=request.hardware_background,
    )
    return PersonalizeResponse(personalized_content=result)
