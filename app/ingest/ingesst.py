
import asyncio
from app.load import load_and_generate
from app.vectorstores.embed import embed_documents
from app.vectorstores.mongo import ingest_to_mongo
from app.core.logger import logger

async def ingest_pipeline(path: str):
    logger.info("Loading data...")
    docs = await load_and_generate(path)

    logger.info("Embedding...")
    docs = await embed_documents(docs)

    logger.info("Ingesting to MongoDB...")
    await ingest_to_mongo(docs)

    logger.success("Ingestion Complete.")

if __name__ == "__main__":
    asyncio.run(ingest_pipeline("enhanced_data_summary.csv"))
