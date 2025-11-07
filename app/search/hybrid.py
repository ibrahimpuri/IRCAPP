from langchain_openai import OpenAIEmbeddings
from langchain_mongodb.vectorstores import MongoDBAtlasVectorSearch
from langchain_mongodb.retrievers.hybrid_search import MongoDBAtlasHybridSearchRetriever
from pymongo import MongoClient
from app.core.config import MONGO_URI, MONGO_DB, MONGO_COLLECTION, OPENAI_API_KEY
from app.core.logger import logger  
import re
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

# MongoDB client setup
try:
    client = MongoClient(MONGO_URI)
    collection = client[MONGO_DB][MONGO_COLLECTION]
    logger.debug(" MongoDB collection loaded successfully.")
except Exception as e:
    logger.error(f" Failed to connect to MongoDB: {e}")
    raise

# Initialize OpenAI Embeddings
try:
    embedding = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    logger.debug(" OpenAI embeddings initialized.")
except Exception as e:
    logger.error(f" Failed to initialize OpenAI embeddings: {e}")
    raise

# VectorStore configuration (semantic search)
vectorstore = MongoDBAtlasVectorSearch(
    collection=collection,
    embedding=embedding,
    text_key="text",
    index_name="vector_index",
    vector_key="embedding"
)

# Hybrid Retriever (BM25 + Vector)
retriever = MongoDBAtlasHybridSearchRetriever(
    vectorstore=vectorstore,
    collection=collection,
    search_index_name="vector_index",
    text_key="text",
    vector_key="embedding",
    top_k=5,
    fulltext_penalty=60.0,
    vector_penalty=60.0
)


def clean_html(raw_html: str) -> str:
    return re.sub('<[^<]+?>', '', raw_html) if raw_html else ""



def extract_field(text: str, field_name: str) -> str:

   
    pattern = rf"{field_name}:\s*(.*?)(?=\n[A-Z][\w ]+:|$)"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else ""

def extract_ticket_ids(text: str):
    pattern = r"\b([A-Z]{3,5}-\d+)(?:#)?\b"
    return re.findall(pattern, text)
def hybrid_search(query: str, top_k: int = 5):
    try:
        retriever.top_k = top_k
        ticket_ids = extract_ticket_ids(query)
        
        direct_hits = []
        if ticket_ids:
            logger.info(f"Looking up direct tickets from query: {ticket_ids}")
            direct_hits = list(collection.find({"metadata.issue_key": {"$in": ticket_ids}}))
        
        # Convert direct hits to match same format
        converted_direct_hits = []
        for doc in direct_hits:
            metadata = doc.get("metadata", {})
            # Extract priority - handle both numeric and string formats
            priority_val = metadata.get("priority") or metadata.get("priority_")
            priority = float(priority_val) if priority_val is not None and priority_val != "" else None
            is_high_priority = metadata.get("is_high_priority") or metadata.get("is_high_priority_")
            
            converted_direct_hits.append({
                "summary": metadata.get("summary", ""),
                "description": metadata.get("description", ""),
                "root_cause": metadata.get("root_cause", ""),
                "solution": metadata.get("permanent_solution", ""),
                "resolution": metadata.get("resolution_steps") or metadata.get("resolution", ""),
                "issue_key": metadata.get("issue_key"),
                "customer_reference_number": metadata.get("customer_reference_number", ""),
                "region": metadata.get("region", ""),
                "product": metadata.get("product", ""),
                "system": metadata.get("system", ""),
                "priority": priority,
                "is_high_priority": bool(is_high_priority) if is_high_priority is not None else False,
                "score": 0.9999
            })

        hybrid_results = retriever.invoke(query)
        logger.info(f"Hybrid search returned {len(hybrid_results)} results.")

        final_results = converted_direct_hits  
        for i, doc in enumerate(hybrid_results):
            nested_meta = doc.metadata.get("metadata", {})
            # Extract priority - handle both numeric and string formats
            priority_val = nested_meta.get("priority") or nested_meta.get("priority_")
            priority = float(priority_val) if priority_val is not None and priority_val != "" else None
            is_high_priority = nested_meta.get("is_high_priority") or nested_meta.get("is_high_priority_")
            
            final_results.append({
                "summary": extract_field(doc.page_content, "Issue Summary"),
                "description": extract_field(doc.page_content, "Issue Description"),
                "root_cause": extract_field(doc.page_content, "Root Cause"),
                "solution": extract_field(doc.page_content, "Permanent Solution") or nested_meta.get("permanent_solution", "Not Available"),
                "resolution": extract_field(doc.page_content, "Resolution Steps") or 
                              extract_field(doc.page_content, "Resolution") or 
                              nested_meta.get("resolution_steps") or 
                              nested_meta.get("resolution") or 
                              "Not Available",
                "issue_key": nested_meta.get("issue_key", f"Issue-{i+1}"),
                "customer_reference_number": nested_meta.get("customer_reference_number", ""),
                "region": nested_meta.get("region", ""),
                "product": nested_meta.get("product", ""),
                "system": nested_meta.get("system", ""),
                "priority": priority,
                "is_high_priority": bool(is_high_priority) if is_high_priority is not None else False,
                "score": round(1 - doc.metadata.get("score", 1.0), 4)
            })

        return final_results

    except Exception as e:
        logger.error(f"Hybrid search error: {e}")
        return []



   

def resolution_has_steps(text: str) -> bool:
    text = text.lower()
    return any(keyword in text for keyword in ["step", "perform", "follow", "execute", "1.", "2.", "- ", "* "])



@tool
def search_related_issues(query: str) -> str:
    """
    Perform hybrid search over issues and return top 5 relevant matches.
    """
    results = hybrid_search(query)
    if not results:
        return "No relevant issues found."

    # Format results cleanly
    formatted = "\n\n".join([
        f"Match #{i+1} (Score: {round(r['score'], 4)}):\nSummary: {r['summary']}\nResolution: {r['resolution']}"
        for i, r in enumerate(results)
    ])
    return formatted


