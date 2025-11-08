import os
import uuid
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from openai import OpenAI
from pydantic import BaseModel, Field

from .memory import memory
from .voice import get_synthesizer

load_dotenv()

app = FastAPI(title="Riverwood AI Voice Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
AGENT_TEMPERATURE = float(os.getenv("AGENT_TEMPERATURE", "0.7"))


class ConversationRequest(BaseModel):
    session_id: Optional[str] = Field(None, description="Unique session identifier")
    user_input: str = Field(..., description="User message text")
    simulate_update: bool = Field(False, description="Add a construction update snippet")


@app.get("/")
def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    if not file:
        return JSONResponse(status_code=400, content={"error": "No file uploaded"})

    try:
        audio_bytes = await file.read()
        transcription = openai_client.audio.transcriptions.create(
            model="whisper-1",
            file=(file.filename, audio_bytes, file.content_type or "audio/mpeg"),
        )
        return {"text": transcription.text.strip()}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"error": str(exc)})


@app.post("/api/conversation")
async def continue_conversation(payload: ConversationRequest):
    session_id = payload.session_id or str(uuid.uuid4())
    user_input = payload.user_input.strip()

    if not user_input:
        return JSONResponse(status_code=400, content={"error": "User input is required"})

    memory.add_user_message(session_id, user_input)

    system_prompt = (
        "You are Miss Riverwood, a warm, cheerful AI voice representative for Riverwood Projects LLP. "
        "You greet people like a friendly neighbour, mix light Hinglish, ask about chai politely, and "
        "share construction progress with confidence. "
        "Always keep responses under 120 words, focus on bond building, and invite follow-up questions."
    )

    if payload.simulate_update:
        system_prompt += (
            "\nToday, mention a quick construction update for Riverwood Estate Sector 7 Kharkhauda – "
            "highlight road paving progress, clubhouse interiors, or landscaped parks coming alive."
        )

    conversation_history = memory.get(session_id)

    try:
        response = openai_client.responses.create(
            model="gpt-4o-mini",
            input=[
                {"role": "system", "content": system_prompt},
                *conversation_history,
            ],
            temperature=AGENT_TEMPERATURE,
            max_output_tokens=300,
        )
        assistant_text = response.output_text.strip()
    except Exception as exc:
        return JSONResponse(status_code=500, content={"error": str(exc)})

    memory.add_assistant_message(session_id, assistant_text)

    try:
        audio_base64 = get_synthesizer().speak(assistant_text)
    except Exception as exc:
        return JSONResponse(status_code=500, content={"error": f"TTS failed: {exc}"})

    return {
        "session_id": session_id,
        "assistant_text": assistant_text,
        "audio_base64": audio_base64,
    }


@app.post("/api/reset")
async def reset_session(session_id: str = Form(...)):
    memory.clear(session_id)
    return {"status": "cleared"}


@app.get("/health")
def health():
    return {"status": "ok"}
