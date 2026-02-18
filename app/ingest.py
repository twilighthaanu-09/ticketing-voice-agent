import os
import json
import base64
import re
from io import BytesIO
from dotenv import load_dotenv
from pypdf import PdfReader

from azure.storage.blob import BlobServiceClient
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

from openai import OpenAI


# ---------------------------------------------------
# LOAD ENV
# ---------------------------------------------------
load_dotenv()

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY = os.getenv("SEARCH_KEY")
INDEX_NAME = os.getenv("INDEX_NAME")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

STORAGE_CONNECTION_STRING = os.getenv("STORAGE_CONNECTION_STRING")
CONTAINER_NAME = os.getenv("CONTAINER_NAME")


# ---------------------------------------------------
# CLIENTS
# ---------------------------------------------------
search_client = SearchClient(
    endpoint=SEARCH_ENDPOINT,
    index_name=INDEX_NAME,
    credential=AzureKeyCredential(SEARCH_KEY),
)

blob_service_client = BlobServiceClient.from_connection_string(
    STORAGE_CONNECTION_STRING
)

openai_client = OpenAI(api_key=OPENAI_API_KEY)


# ---------------------------------------------------
# HELPERS
# ---------------------------------------------------

def safe_id(text):
    return base64.urlsafe_b64encode(text.encode()).decode().strip("=")


def get_embedding(text):
    response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding


def extract_json_from_text(text):
    """
    Extract first valid JSON object safely from model response.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except:
        return None


def extract_kb_entry(raw_text, page_number):
    prompt = f"""
You are an enterprise IT knowledge extraction agent.

Extract structured KB data from this document page.

Return ONLY valid JSON:

{{
  "is_useful": true,
  "title": "...",
  "category": "...",
  "symptom": "...",
  "resolution": "...",
  "search_text": "..."
}}

If page is not useful:
{{ "is_useful": false }}

TEXT:
{raw_text[:3500]}
"""

    try:
        response = openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )

        content = response.choices[0].message.content.strip()
        data = extract_json_from_text(content)

        if not data:
            print(f"   ⚠️ No valid JSON found on page {page_number}")
            return None

        return data

    except Exception as e:
        print(f"   ❌ Extraction error on page {page_number}: {e}")
        return None


# ---------------------------------------------------
# MAIN INGESTION
# ---------------------------------------------------

def ingest():
    print("\n🚀 Starting KB ingestion...\n")

    container_client = blob_service_client.get_container_client(CONTAINER_NAME)
    blobs = container_client.list_blobs()

    documents_to_upload = []
    total_indexed = 0

    for blob in blobs:
        if not blob.name.lower().endswith(".pdf"):
            continue

        print(f"\n📄 Processing {blob.name}")

        blob_client = container_client.get_blob_client(blob)
        stream = BytesIO()
        blob_client.download_blob().readinto(stream)

        reader = PdfReader(stream)

        for i, page in enumerate(reader.pages):
            text = page.extract_text()

            if not text or len(text.strip()) < 100:
                continue

            data = extract_kb_entry(text, i + 1)

            if not data or not data.get("is_useful"):
                continue

            try:
                embedding = get_embedding(data["search_text"])
            except Exception as e:
                print(f"   ❌ Embedding failed on page {i+1}: {e}")
                continue

            # IMPORTANT: No "source" field here
            doc = {
                "id": safe_id(f"{blob.name}-{i}"),
                "title": data.get("title", "Unknown"),
                "category": data.get("category", "General"),
                "content": f"Symptom: {data.get('symptom','')}\n\nResolution: {data.get('resolution','')}",
                "content_vector": embedding,
            }

            documents_to_upload.append(doc)
            total_indexed += 1

            print(f"   ✅ Indexed page {i+1}")

            if len(documents_to_upload) >= 20:
                search_client.upload_documents(documents_to_upload)
                documents_to_upload = []

    if documents_to_upload:
        search_client.upload_documents(documents_to_upload)

    print(f"\n🎉 Total Indexed Documents: {total_indexed}")
    print(f"🎯 Uploaded to Azure AI Search index: {INDEX_NAME}\n")


# ---------------------------------------------------
# RUN
# ---------------------------------------------------

if __name__ == "__main__":
    ingest()
