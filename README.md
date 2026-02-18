pip install -r requirements.txt



to run : uvicorn app.main:app --reload

to check freshservices mock app:http://127.0.0.1:8000/freshservice/tickets

# Enterprise Voice Helpdesk Agent (POC)

## Overview
This is a Proof-of-Concept Voice AI Helpdesk Agent integrated with:

- OpenAI Transcription
- Azure AI Search (Vector Search)
- LLM-based ticket classification
- Mock Freshservice ticket creation
- Text-to-Speech response

## Architecture Flow

User speaks  
→ Transcription  
→ Embedding  
→ Azure Vector Search  
→ LLM classification  
→ Freshservice ticket creation  
→ Spoken response  

## Tech Stack

- FastAPI
- OpenAI API
- Azure AI Search
- WebSocket Realtime Audio
- In-memory Mock Ticket Store

## Run Locally

```bash
uvicorn app.main:app --reload
