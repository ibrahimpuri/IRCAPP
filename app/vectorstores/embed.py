from langchain_openai import OpenAIEmbeddings
import os
from app.core.config import OPENAI_API_KEY
from dotenv import load_dotenv
import asyncio

from dotenv import load_dotenv

load_dotenv()


embedding_model = OpenAIEmbeddings(api_key=OPENAI_API_KEY)



async def embed_documents(documents: list[dict]) -> list[dict]:
    texts = [doc["text"] for doc in documents]
    embeddings = await asyncio.to_thread(embedding_model.embed_documents, texts)

    for doc, emb in zip(documents, embeddings):
        doc["embedding"] = emb
    return documents
