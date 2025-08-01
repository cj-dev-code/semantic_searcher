from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from azure.search.documents import SearchClient
from azure.search.documents._generated.models import Vector
from azure.core.credentials import AzureKeyCredential
from transformers import pipeline
import voyageai
import os
from openai import OpenAI



# 🌱 Load environment variables
load_dotenv()


vo = voyageai.Client()
# 🔑 Credentials
endpoint = os.getenv("AZURE_AAIS_ENDPT")
key = os.getenv("AZURE_AAIS_KEY")
index_name = "main"

# ⚠️ Set API version to enable vector search
client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=AzureKeyCredential(key),
    api_version="2023-07-01-Preview"  # 💡 This unlocks vector search
)
clientt = OpenAI()
# 🤖 Embedding model
# embedder = pipeline("feature-extraction", model="sentence-transformers/all-MiniLM-L6-v2")
def embed(text):
    #response = vo.embed([text], model="voyage-3.5", input_type="document")
    #response = voyage.embed([text], model="voyage-3.5")  # or "voyage-lite-01"
    # response = embedder(text)
    response = clientt.embeddings.create(
    input=text,
    model="text-embedding-3-large",
    dimensions=1024 
    )
    return response.data[0].embedding
    #return response.embeddings[0]  # returns a list[float]

# 🧠 FastAPI setup
app = FastAPI()

class QueryRequest(BaseModel):
    query: str

@app.post("/search")
async def vector_search(query_request: QueryRequest):
    query = query_request.query
    vector = embed(query)

    import inspect
    print(inspect.signature(client.search))


    results = client.search(
    search_text=None,
    vectors=[
        Vector(
            value=vector,
            k=5,
            fields="embedding"
        )
    ],
    select=["text", "source"]
)

    # 📤 Format response for Gradio
    return {
        "results": [
            {"text": r["text"], "source": r["source"]}
            for r in results
        ]
    }
