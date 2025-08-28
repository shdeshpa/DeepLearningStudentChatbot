from pydantic import BaseModel
from typing import Optional

class SearchResponse(BaseModel):
    similarity: float
    chunk_text: str
    document_id: int
    document_title: str
    document_path: str
    document_source: str

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    min_similarity: Optional[float] = 0.5
    source_filter: Optional[str] = None 