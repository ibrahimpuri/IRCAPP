

from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import MONGO_URI, MONGO_DB, MONGO_COLLECTION
from app.core.logger import logger

try:
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[MONGO_DB]
    collection = db[MONGO_COLLECTION]
    logger.info(" MongoDB connection established.")
except Exception as e:
    logger.error(f" Failed to connect to MongoDB: {e}")
    raise


# Ingest documents into MongoDB
async def ingest_to_mongo(docs: list[dict]):
    if not docs:
        logger.warning(" No documents to ingest.")
        return

    try:
        records = [
            {
                "text": doc["text"],
                "embedding": doc["embedding"],
                "metadata": doc["metadata"]
            }
            for doc in docs
        ]
        result = await collection.insert_many(records)
        logger.info(f" Inserted {len(result.inserted_ids)} documents into MongoDB.")
    except Exception as e:
        logger.error(f" Error during MongoDB ingestion: {e}")
