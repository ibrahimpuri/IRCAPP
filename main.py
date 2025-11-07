# main.py
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import uvicorn

from app.search.hybrid import hybrid_search

app = FastAPI(title="Ticket Search API")

@app.get("/search")
def search_tickets(query: str = Query(..., min_length=3), top_k: int = 3):
    results = hybrid_search(query, top_k=top_k)
    return JSONResponse(content={
        "query": query,
        "top_results": [
            {
                "issue_id": r.get("issue_id"),
                "summary": r.get("summary"),
                "description": r.get("description"),
                "root_cause": r.get("root_cause"),
                "possible_solution": r.get("solution")  
            }
            for r in results
        ]
    })

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
