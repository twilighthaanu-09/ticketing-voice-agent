import os
from openai import OpenAI
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from dotenv import load_dotenv

load_dotenv()

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY = os.getenv("SEARCH_KEY")
INDEX_NAME = os.getenv("INDEX_NAME")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

search_client = SearchClient(
    endpoint=SEARCH_ENDPOINT,
    index_name=INDEX_NAME,
    credential=AzureKeyCredential(SEARCH_KEY),
)

openai_client = OpenAI(api_key=OPENAI_API_KEY)


def search_kb(query: str, top_k: int = 5):

    # Create embedding
    embedding = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    ).data[0].embedding

    # Proper Azure Vector Query (NEW FORMAT)
    results = search_client.search(
        search_text=None,
        vector_queries=[
            {
                "kind": "vector",  # ✅ REQUIRED
                "vector": embedding,
                "fields": "content_vector",
                "k": top_k
            }
        ]
    )

    return list(results)
