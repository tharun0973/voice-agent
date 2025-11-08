# Riverwood AI Voice Agent Prototype

A 1–2 minute-ready demo for the Riverwood Projects LLP internship challenge. Meet **Miss Riverwood** – a Hinglish-first concierge that remembers your last chat, shares construction progress, and speaks back with a human-like voice.

## ✨ Features
- Warm, locally flavoured greeting and conversation flow
- Text or hold-to-record voice input (browser mic)
- Contextual replies powered by GPT-4o-mini with lightweight session memory
- Optional Riverwood Estate construction update baked into the response
- ElevenLabs voice synthesis for natural playback

## 🚀 Quick Start

### 1. Clone & enter the project
```bash
cd ~/Desktop/riverwoodagent
```

### 2. Create a virtual environment (recommended)
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure API keys
Copy `.env.example` to `.env` and fill in your credentials:
```
OPENAI_API_KEY=sk-...
ELEVENLABS_API_KEY=...
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # or your favourite voice
AGENT_TEMPERATURE=0.7
```

**You need:**
- An OpenAI API key with access to `gpt-4o-mini` and `whisper-1`
- An ElevenLabs API key (and voice ID) for realistic TTS

> Tip: Voice IDs live in the ElevenLabs dashboard. Pick a voice that feels warm and trustworthy.

### 5. Run the app
```bash
uvicorn app.main:app --reload
```

Visit [http://127.0.0.1:8000](http://127.0.0.1:8000) and start chatting.

## 🗣️ Demo Flow
1. Miss Riverwood greets the user (`Namaste, chai pe li?`).
2. User replies via text or voice.
3. Backend sends the full conversation history to GPT-4o-mini.
4. Response text is stored, converted to speech via ElevenLabs, and streamed back.
5. Optional checkbox triggers a ready-made construction progress update.

## 🧠 Memory
The lightweight session memory tracks the ongoing conversation in-memory keyed by `session_id`. Browser local storage keeps the session alive across refreshes. For production, plug into Redis or a database.

## 💰 Cost Snapshot (per minute of usage)
- GPT-4o-mini (~$0.005 per 1K output tokens)
- Whisper transcription (~$0.006 / minute of audio)
- ElevenLabs TTS (~$0.30 per 100K characters)
Overall, a typical 90-second interaction stays well under $0.05.

## 📝 Submission Checklist
- Record a Loom or screen capture showing:
  - Greeting, user reply, contextual response, and audio playback
  - Memory carry-over (ask a follow-up question)
  - Optional construction update toggle
- Add a short technical note summarising stack and infra cost (adapt the above lines)
- Email your demo + note to `radhika.goyal@riverwoodindia.com`

## 🧩 Extending the Prototype
- Swap ElevenLabs for Play.ht or Azure TTS based on cost/locale
- Persist memory per user in Redis, Supabase, or DynamoDB
- Integrate Twilio for outbound calling campaigns
- Stream responses in realtime with the OpenAI Realtime API

Good luck – and don’t forget to ask about chai! ☕️
