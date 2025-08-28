from sqlalchemy import inspect
from common.base_repository import BaseRepository
from typing import List, Optional
from .chunker_datamodel import ChunksDocument
from parser.db_models.parser_datamodel import CrawledContent
from sqlalchemy.orm import Session
from loguru import logger

class ChunkerRepository(BaseRepository):
    def __init__(self, database):
        super().__init__(database)
        self.model = ChunksDocument

    def get_document_content_by_id(self, document_content_id: int, session: Session = None) -> Optional[CrawledContent]:
        """Retrieves a document content by its ID."""
        if session is None:
            with self.session_scope() as session:
                return session.query(CrawledContent).filter(
                    CrawledContent.id == document_content_id
                ).first()
        else:
            return session.query(CrawledContent).filter(
                CrawledContent.id == document_content_id
            ).first()

    def save_chunk(self, document_content_id: int, chunk_index: int, chunk_text: str, chunk_type: str = 'original') -> Optional[int]:
        """Stores a text chunk in the database and returns its chunk_id."""
        try:
            with self.session_scope() as session:
                chunk = ChunksDocument(
                    document_content_id=document_content_id,
                    chunk_index=chunk_index,
                    chunk_text=chunk_text,
                    chunk_type=chunk_type
                )
                session.add(chunk)
                session.flush()  # Flush to get the id
                return chunk.id
        except Exception as e:
            logger.error(f"Error inserting chunk: {e}")
            return None

    def get_chunk_by_index(self, chunk_id: int, session: Session = None) -> ChunksDocument:
        """Retrieves a specific chunk by chunk_index."""
        if session is None:
            with self.session_scope() as session:
                chunk = session.query(ChunksDocument).filter(
                    ChunksDocument.id == chunk_id
                ).first()
            if chunk:
                return chunk
            return None
        else:
            chunk = session.query(self.model).filter(
                self.model.id == chunk_id
            ).first()
            return chunk

    def get_all_chunks(self) -> List[dict]:
        """Retrieves all chunks from the database."""
        with self.session_scope() as session:
            chunks = session.query(ChunksDocument).all()
            return [{
                "chunk_id": chunk.id,
                "document_content_id": chunk.document_content_id,
                "chunk_text": chunk.chunk_text,
                "chunk_type": chunk.chunk_type,
                "created_at": chunk.created_at
            } for chunk in chunks]

    def save_all_chunks(self, chunks: List[dict]) -> None:
        """Stores multiple chunks in the database."""
        with self.session_scope() as session:
            for chunk_data in chunks:
                chunk = ChunksDocument(
                    document_content_id=chunk_data['document_content_id'],
                    chunk_index=chunk_data['chunk_index'],
                    chunk_text=chunk_data['chunk_text'],
                    chunk_type=chunk_data.get('chunk_type', 'original')
                )
                session.add(chunk)

    def get_chunks_by_document_content_id(self, document_content_id: int) -> List[dict]:
        """Retrieves all chunks for a specific document content."""
        with self.session_scope() as session:
            chunks = session.query(ChunksDocument).filter(
                ChunksDocument.document_content_id == document_content_id
            ).all()
            return [{
                "chunk_index": chunk.chunk_index,
                "document_content_id": chunk.document_content_id,
                "chunk_text": chunk.chunk_text,
                "chunk_type": chunk.chunk_type,
                "created_at": chunk.created_at
            } for chunk in chunks]

    def delete_chunks_by_document_content_id(self, document_content_id: int) -> None:
        """Deletes all chunks associated with a document content."""
        with self.session_scope() as session:
            session.query(ChunksDocument).filter(
                ChunksDocument.document_content_id == document_content_id
            ).delete()

    def save_document(self, document):
        with self.session_scope() as session:
            session.add(document)
   
    def save_all_documents(self, documents):
        with self.session_scope() as session:
            for document in documents:
                session.add(document)

    def save_content(self, content):
        with self.session_scope() as session:
            session.add(content)
    
    def get_all_tables(self):
        with self.session_scope() as session:
            # Get all table names from the database
            inspector = inspect(self.database.engine)
            tables = inspector.get_table_names()
            return tables            
