from common.database import Database
from chunker.db_models.chunker_datamodel import ChunksDocument
from parser.db_models.parser_datamodel import CrawledDocument
from chunker.db_models.chunker_repository import ChunkerRepository
from typing import List

class Chunker:
    def __init__(self, database: Database, chunker_repository: ChunkerRepository):
        self.database = database
        self.chunker_repository = chunker_repository

    def get_chunks(self, document: CrawledDocument):
        chunks = self.chunker_repository.get_chunks_by_document_content_id(document.content.id)
        return chunks
    
    def save_chunks(self, chunks: List[ChunksDocument]):
        self.chunker_repository.save_all_documents(chunks)
        
    def create_chunks(self, documents: List[CrawledDocument], chunker_model):
        """Create chunks for multiple documents using the provided chunker model."""
        all_chunk_documents = []
        
        for document in documents:
            chunks = chunker_model(document.content.content)
            
            for i, chunk in enumerate(chunks):
                chunk_text = chunk.text if hasattr(chunk, 'text') else str(chunk)
                chunk_doc = ChunksDocument(
                    document_content_id=document.content.id,
                    chunk_index=i,
                    chunk_text=chunk_text,
                    chunk_type='original'
                )
                all_chunk_documents.append(chunk_doc)
        
        self.save_chunks(all_chunk_documents)

