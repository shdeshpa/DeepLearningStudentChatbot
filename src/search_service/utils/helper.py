from typing import Optional, List
from loguru import logger
import numpy as np

from embeddings.embedding_generator import EmbeddingGenerator
from embeddings.indexer import Indexer
from common.database import Database
from common.base_repository import BaseRepository
from chunker.db_models.chunker_repository import ChunkerRepository
from parser.db_models.parsed_repository import ParserRepository
from search_service.utils.models import SearchResponse


class Helper:
    def __init__(self):
        self.database = Database()
        self.embedding_generator = EmbeddingGenerator(self.database)
        self.chunker_repository = ChunkerRepository(self.database)
        self.parser_repository = ParserRepository(self.database)
        self.indexer = Indexer()
        self.base_repo = BaseRepository(self.database)
        
    def search_documents(
        self, 
        query: str, 
        top_k: int = 5, 
        min_similarity: float = 0.5, 
        source_filter: Optional[str] = None
    ) -> List[SearchResponse]:
        """Search for documents using semantic similarity.
        
        Args:
            query: Search query text
            top_k: Number of results to return
            min_similarity: Minimum similarity threshold
            source_filter: Optional filter for document source
            
        Returns:
            List of SearchResponse objects sorted by similarity
        """
        logger.info(f"Searching for documents with query: {query}")
        
        # Generate embedding for the query
        query_embedding = self.embedding_generator.embed_text(query)
        
        # Search in Qdrant
        search_results = self.indexer.search(np.array(query_embedding), k=top_k)
        
        results = []
        for result in search_results:
            # Extract metadata from Qdrant result
            payload = result.payload
            score = result.score
            
            # Skip results below minimum similarity threshold
            if score < min_similarity:
                continue
                
            with self.base_repo.session_scope() as session:
                # Get chunk and document details
                chunk = self.chunker_repository.get_chunk_by_index(payload['chunk_id'], session=session)
                if not chunk:
                    continue
                
                # Get document_content to get document_id
                document_content = self.chunker_repository.get_document_content_by_id(chunk.document_content_id, session=session)
                if not document_content:
                    continue
                    
                # Get document using document_id from document_content
                document = self.parser_repository.get_document_by_id(document_content.document_id, session=session)
                if not document:
                    continue
                
                # Apply source filter if specified
                if source_filter and document.source != source_filter:
                    continue
                    
                results.append(SearchResponse(
                    similarity=score,
                    chunk_text=chunk.chunk_text,
                    document_id=document.id,  # Use document.id instead of chunk.document_id
                    document_title=document.title,
                    document_path=document.path,
                    document_source=document.source
                ))
        
        # Sort results by similarity score
        results.sort(key=lambda x: x.similarity, reverse=True)
        return results
        
    def get_chunk_by_index(self, index: int) -> str:
        """Get a chunk's text by its index.
        
        Args:
            index: The chunk index to retrieve
            
        Returns:
            The text content of the chunk
        """
        chunk = self.chunker_repository.get_chunk_by_index(index)
        return chunk.chunk_text if chunk else ""
    