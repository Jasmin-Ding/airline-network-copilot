from pathlib import Path
from dotenv import load_dotenv

# Ensure env loads no matter where uvicorn is launched
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_PATH)

from fastapi import FastAPI, HTTPException
from app.service import chat_service
from app.schemas import ChatRequest, ChatResponse

app = FastAPI(title="Airline Network Copilot")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse, tags=["Chat"], summary="Chat with the copilot")
def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = chat_service(request.message)

        if isinstance(result, str):
            return ChatResponse(answer=result)

        if isinstance(result, dict):
            return ChatResponse(**result)

        return ChatResponse(answer=str(result))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))