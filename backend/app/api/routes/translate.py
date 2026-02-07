from fastapi import APIRouter
from pydantic import BaseModel
from app.agents.translate_agent import translate_to_urdu

router = APIRouter(prefix="/api/v1", tags=["translate"])


class TranslateRequest(BaseModel):
    chapter_content: str


class TranslateResponse(BaseModel):
    translated_content: str


@router.post("/translate", response_model=TranslateResponse)
async def translate(request: TranslateRequest):
    """Translate chapter content to Urdu."""
    result = await translate_to_urdu(
        chapter_content=request.chapter_content,
    )
    return TranslateResponse(translated_content=result)
