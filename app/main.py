import os
import json
import uuid
import base64
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
from openai import OpenAI

from .kb_search import search_kb
from .config import OPENAI_API_KEY, OPENAI_MODEL

app = FastAPI(title="Enterprise Voice Helpdesk Agent")
client = OpenAI(api_key=OPENAI_API_KEY)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(BASE_DIR, "web", "templates")

# ----------------------------
# Mock Ticket Store
# ----------------------------
MOCK_TICKETS = []

# ----------------------------
# Serve UI
# ----------------------------
@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    with open(os.path.join(TEMPLATES_DIR, "voice.html"), "r", encoding="utf-8") as f:
        return f.read()

# ----------------------------
# View Tickets
# ----------------------------
@app.get("/freshservice/tickets")
async def list_tickets():
    return {
        "total": len(MOCK_TICKETS),
        "tickets": MOCK_TICKETS
    }

# ----------------------------
# Voice Endpoint
# ----------------------------
@app.post("/voice")
async def process_voice(audio: UploadFile = File(...)):

    # Read audio bytes properly
    audio_bytes = await audio.read()

    # 1️⃣ TRANSCRIBE
    transcript_response = client.audio.transcriptions.create(
        model="whisper-1",
        file=(audio.filename or "audio.webm", audio_bytes, audio.content_type)
    )

    transcript = transcript_response.text

    # 2️⃣ VECTOR SEARCH
    kb_results = search_kb(transcript)
    context = "\n\n".join([r.get("content", "") for r in kb_results[:5]])

    # 3️⃣ CLASSIFY
    prompt = f"""
You are an enterprise IT helpdesk AI.

User Query:
{transcript}

Knowledge Base:
{context}

Return ONLY JSON:

{{
  "category":"",
  "subcategory":"",
  "resolution":"",
  "priority":""
}}

Priority must be Low, Medium, or High.
"""

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0
    )

    result = json.loads(response.choices[0].message.content)

    # 4️⃣ CREATE MOCK TICKET
    ticket = {
        "ticket_id": str(uuid.uuid4()),
        "category": result["category"],
        "subcategory": result["subcategory"],
        "priority": result["priority"],
        "resolution": result["resolution"]
    }

    MOCK_TICKETS.append(ticket)

    # 5️⃣ BUILD RESPONSE
    spoken_text = f"""
Hello.

Your issue is categorized under {ticket['category']}.

Subcategory: {ticket['subcategory']}.

Priority level: {ticket['priority']}.

A support ticket has been created.

Your ticket number is {ticket['ticket_id']}.

Is there anything else I can help you with?
"""

    # 6️⃣ TTS
    speech = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=spoken_text
    )

    audio_output = speech.read()
    audio_base64 = base64.b64encode(audio_output).decode()

    return {
        "transcript": transcript,
        "ticket": ticket,
        "audio": audio_base64
    }
