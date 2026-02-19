from dotenv import load_dotenv
load_dotenv()

import os
import uuid
import base64
import json
import logging
from enum import Enum

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from openai import OpenAI
from pydantic import BaseModel

import guardrails as gd

from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace

# ---------------------------------
# Azure App Insights
# ---------------------------------
if os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"):
    configure_azure_monitor()

tracer = trace.get_tracer(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------
# OpenAI Setup
# ---------------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY missing in .env")

client = OpenAI(api_key=OPENAI_API_KEY)
OPENAI_MODEL = "gpt-4o-mini"

app = FastAPI(title="Enterprise Voice Helpdesk Agent")

# ---------------------------------
# Guardrails Schema
# ---------------------------------

class Priority(str, Enum):
    Low = "Low"
    Medium = "Medium"
    High = "High"

class TicketClassification(BaseModel):
    category: str
    subcategory: str
    resolution: str
    priority: Priority

guard = gd.Guard.from_pydantic(TicketClassification)

MOCK_TICKETS = []

# ---------------------------------
# UI
# ---------------------------------
@app.get("/", response_class=HTMLResponse)
async def home():
    return open("web/templates/voice.html").read()

# ---------------------------------
# View Tickets (Mock Freshservice)
# ---------------------------------
@app.get("/freshservice/tickets")
async def view_tickets():
    return {"total": len(MOCK_TICKETS), "tickets": MOCK_TICKETS}

# ---------------------------------
# Voice Processing
# ---------------------------------
@app.post("/voice")
async def process_voice(audio: UploadFile = File(...)):

    with tracer.start_as_current_span("voice_pipeline"):

        audio_bytes = await audio.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Empty audio")

        # 1️⃣ Transcription
        transcript_response = client.audio.transcriptions.create(
            model="whisper-1",
            file=(audio.filename or "audio.webm", audio_bytes, audio.content_type)
        )

        transcript = transcript_response.text
        logger.info(f"Transcript: {transcript}")

        # 2️⃣ Guardrails Classification
        try:
            validation = guard(
                llm_api=client.chat.completions.create,
                model=OPENAI_MODEL,
                prompt_params={
                    "input": transcript
                },
                messages=[
                    {
                        "role": "system",
                        "content": "Classify IT issue and return category, subcategory, resolution and priority (Low/Medium/High)."
                    },
                    {
                        "role": "user",
                        "content": transcript
                    }
                ],
                temperature=0
            )

            validated = validation.validated_output

            logger.info(f"Guardrails validated output: {validated}")

        except Exception as e:
            logger.error(f"Guardrails validation failed: {str(e)}")
            validated = {
                "category": "General",
                "subcategory": "Unclassified",
                "resolution": "Manual review required",
                "priority": "Medium"
            }

        # 3️⃣ Create Ticket
        ticket_id = str(uuid.uuid4())
        ticket = {"ticket_id": ticket_id, **validated}
        MOCK_TICKETS.append(ticket)

        logger.info(f"Ticket Created: {ticket_id}")

        # 4️⃣ TTS Response
        spoken_text = f"""
This is IT Helpdesk.
Your ticket has been created.
Category: {ticket['category']}.
Priority: {ticket['priority']}.
Your ticket number is {ticket_id}.
"""

        speech = client.audio.speech.create(
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=spoken_text
        )

        audio_out = base64.b64encode(speech.read()).decode()

        return {
            "transcript": transcript,
            "ticket": ticket,
            "audio": audio_out
        }
