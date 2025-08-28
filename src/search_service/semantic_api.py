from fastapi import FastAPI, HTTPException, Query
from typing import List
from search_service.utils.models import SearchRequest, SearchResponse
from search_service.utils.helper import Helper
from loguru import logger
import uvicorn

app = FastAPI(
    title="Document Search API",
    description="API for semantic search across documents",
    version="1.0.0"
)

helper = Helper()

@app.post("/search", response_model=List[SearchResponse])
async def search_api(request: SearchRequest):
    """
    Search for documents using semantic similarity.
    
    Parameters:
    - query: Search query text
    - top_k: Number of results to return (default: 5)
    - min_similarity: Minimum similarity threshold (default: 0.5)
    - source_filter: Filter results by document source
    """
    try:
    # Generate embedding for the query
        results = helper.search_documents(
           query=request.query,
           top_k=request.top_k,
           min_similarity=request.min_similarity,
           source_filter=request.source_filter
        )
        return results

    # # Filter results
    # filtered_results = [
    #     result for result in results 
    #     if result["similarity"] >= request.min_similarity
    #     and (request.source_filter is None or result["document_source"] == request.source_filter)
    # ]
    
    # return filtered_results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sources", response_model=List[str])
async def get_available_sources():
    """Get list of available document sources for filtering"""
    # try:
    #     with search_service.parser_repo.session_scope() as session:
    #         sources = session.query(search_service.parser_repo.model.source).distinct().all()
    #         return [source[0] for source in sources if source[0]]
    # except Exception as e:
    #     raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/chunk/{index}")
async def get_chunk(index: int):
    """Get a chunk by index"""
    logger.info(f"Getting chunk with index: {index}")
    try:
        return helper.get_chunk_by_index(index)
    except Exception as e:
        logger.error(f"Error getting chunk with index: {index}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
