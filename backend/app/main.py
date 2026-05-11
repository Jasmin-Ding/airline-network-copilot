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


@app.post("/chat")
def chat(req: ChatRequest):

    try:
        return chat_service(req.message)

    except Exception as e:
        print("CHAT ERROR:", e)
        raise e