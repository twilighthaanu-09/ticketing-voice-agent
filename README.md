# Enterprise Voice Helpdesk Agent (KB + Guardrails + Azure Monitoring)

## Overview

This project is a FastAPI based AI Voice/Knowledge‑Base Helpdesk Agent.
It accepts user queries (text/voice), searches a knowledge base, applies guardrails, and returns a safe AI response while logging telemetry to Azure Application Insights.

The goal: Production‑ready LLM service with

* Retrieval (KB Search)
* Safety (Guardrails)
* Observability (OpenTelemetry + Azure Monitor)
* Structured API (FastAPI)

---

## Architecture

Client (voice.html)
↓
FastAPI Server (main.py)
↓
Knowledge Base Search (kb_search.py)
↓
Guardrails Validation
↓
OpenAI Response Generation
↓
Telemetry → Azure App Insights

---

## Features

• Knowledge base retrieval
• Guardrails validation for unsafe queries
• Azure OpenAI LLM responses
• Application Insights tracing
• Structured logging
• HTML voice interface
• Docker support

---

## Project Structure

app/
main.py              → FastAPI routes + tracing + guardrails
kb_search.py         → Knowledge base search logic
ingest.py            → KB ingestion
config.py            → Config loader
web/
templates/
voice.html         → UI interface
.env                   → Secrets
Dockerfile
requirements.txt
README.md

---

## Environment Variables (.env)

OPENAI_API_KEY=
OPENAI_BASE_URL=
OPENAI_MODEL=
APPLICATIONINSIGHTS_CONNECTION_STRING=

---

## Installation

### 1. Create environment

python -m venv venv
venv\Scripts\activate

### 2. Install dependencies

pip install -r requirements.txt

### 3. Run server

uvicorn app.main:app --reload --port 8000

Open:
[http://localhost:8000](http://localhost:8000)

---

## Docker Run

docker build -t voice-agent .
docker run -p 8000:8000 voice-agent

---

## Observability (Azure Monitor)

If APPLICATIONINSIGHTS_CONNECTION_STRING is provided:

• traces are automatically exported
• request spans recorded
• failures captured

---

## Guardrails Behavior

The system blocks:

* VPN bypass attempts
* secrets extraction
* prompt injection attempts

If unsafe:
→ Returns safe refusal response
→ Logs security event

---

## API Endpoints

POST /query
Send user question

GET /
Loads UI page

---

## Logging

Logs include:

* user query
* KB match status
* guardrail result
* LLM response
* telemetry trace id

---

## requirements.txt

```
fastapi
uvicorn
python-dotenv
openai
pydantic
guardrails-ai
azure-monitor-opentelemetry
opentelemetry-api
opentelemetry-sdk
jinja2
python-multipart
requests
```

---

## Git Commit Steps

# stage changes

git add .

# commit

git commit -m "feat: add guardrails + azure monitoring + kb search integration"

# push

git push origin main

---

## Production Notes

Always keep .env in .gitignore
Never commit API keys
Enable App Insights before deployment

---

## Author

AI Voice Helpdesk POC



(venv) PS C:\Users\DELL\Downloads\voiceagent_kb_poc> pip show azure-monitor-opentelemetry
Name: azure-monitor-opentelemetry
Version: 1.8.6
Summary: Microsoft Azure Monitor Opentelemetry Distro Client Library for Python
Home-page: https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/monitor/azure-monitor-opentelemetry
Author: Microsoft Corporation
Author-email: ascl@microsoft.com
License: MIT License
Location: C:\Users\DELL\Downloads\voiceagent_kb_poc\venv\Lib\site-packages
Requires: azure-core, azure-core-tracing-opentelemetry, azure-monitor-opentelemetry-exporter, opentelemetry-instrumentation-django, opentelemetry-instrumentation-fastapi, opentelemetry-instrumentation-flask, opentelemetry-instrumentation-psycopg2, opentelemetry-instrumentation-requests, opentelemetry-instrumentation-urllib, opentelemetry-instrumentation-urllib3, opentelemetry-resource-detector-azure, opentelemetry-sdk
Required-by:
(venv) PS C:\Users\DELL\Downloads\voiceagent_kb_poc> pip show opentelemetry-api
Name: opentelemetry-api
Version: 1.39.0
Summary: OpenTelemetry Python API
Home-page: https://github.com/open-telemetry/opentelemetry-python/tree/main/opentelemetry-api
Author:
Author-email: OpenTelemetry Authors <cncf-opentelemetry-contributors@lists.cncf.io>
License-Expression: Apache-2.0
Location: C:\Users\DELL\Downloads\voiceagent_kb_poc\venv\Lib\site-packages
Requires: importlib-metadata, typing-extensions
Required-by: azure-core-tracing-opentelemetry, azure-monitor-opentelemetry-exporter, opentelemetry-exporter-otlp-proto-grpc, opentelemetry-exporter-otlp-proto-http, opentelemetry-instrumentation, opentelemetry-instrumentation-asgi, opentelemetry-instrumentation-dbapi, opentelemetry-instrumentation-django, opentelemetry-instrumentation-fastapi, opentelemetry-instrumentation-flask, opentelemetry-instrumentation-psycopg2, opentelemetry-instrumentation-requests, opentelemetry-instrumentation-urllib, opentelemetry-instrumentation-urllib3, opentelemetry-instrumentation-wsgi, opentelemetry-sdk, opentelemetry-semantic-conventions
(venv) PS C:\Users\DELL\Downloads\voiceagent_kb_poc> pip show opentelemetry-sdk
Name: opentelemetry-sdk
Version: 1.39.0
Summary: OpenTelemetry Python SDK
Home-page: https://github.com/open-telemetry/opentelemetry-python/tree/main/opentelemetry-sdk
Author:
Author-email: OpenTelemetry Authors <cncf-opentelemetry-contributors@lists.cncf.io>
License-Expression: Apache-2.0
Location: C:\Users\DELL\Downloads\voiceagent_kb_poc\venv\Lib\site-packages
Requires: opentelemetry-api, opentelemetry-semantic-conventions, typing-extensions
Required-by: azure-monitor-opentelemetry, azure-monitor-opentelemetry-exporter, guardrails-ai, opentelemetry-exporter-otlp-proto-grpc, opentelemetry-exporter-otlp-proto-http, opentelemetry-resource-detector-azure
(venv) PS C:\Users\DELL\Downloads\voiceagent_kb_poc> pip show guardrails-ai
Name: guardrails-ai
Version: 0.4.5
Summary: Adding guardrails to large language models.
Home-page:
Author: Guardrails AI
Author-email: contact@guardrailsai.com
License: Apache-2.0
Location: C:\Users\DELL\Downloads\voiceagent_kb_poc\venv\Lib\site-packages
Requires: coloredlogs, griffe, guardrails-api-client, jwt, langchain-core, lxml, nltk, openai, opentelemetry-exporter-otlp-proto-grpc, opentelemetry-exporter-otlp-proto-http, opentelemetry-sdk, pip, pydantic, pydash, python-dateutil, regex, requests, rich, rstr, tenacity, tiktoken, typer, typing-extensions
Required-by:
(venv) PS C:\Users\DELL\Downloads\voiceagent_kb_poc> pip show openai
Name: openai
Version: 1.109.1
Summary: The official Python library for the openai API
Home-page: https://github.com/openai/openai-python
Author:
Author-email: OpenAI <support@openai.com>
License: Apache-2.0
Location: C:\Users\DELL\Downloads\voiceagent_kb_poc\venv\Lib\site-packages
Requires: anyio, distro, httpx, jiter, pydantic, sniffio, tqdm, typing-extensions
Required-by: guardrails-ai
(venv) PS C:\Users\DELL\Downloads\voiceagent_kb_poc> 