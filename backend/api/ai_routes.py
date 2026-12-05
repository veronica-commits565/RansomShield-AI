from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.generative_ai.ai_assistant import ask_assistant
from backend.generative_ai.gemini_config import gemini_status

router = APIRouter(prefix="/ai", tags=["AI Assistant"])
class QuestionInput(BaseModel):
    question: str = Field(min_length=2, max_length=2000)

@router.get("/status")
def assistant_status():
    return gemini_status()

@router.post("/ask")
def ask_question(data: QuestionInput):
    try:
        return {"question": data.question, **ask_assistant(data.question)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Assistant error: {exc}")
