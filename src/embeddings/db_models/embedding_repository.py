from sqlalchemy import inspect
from common.base_repository import BaseRepository
from typing import List, Optional
from embeddings.db_models.embedding_datamodel import EmbeddingDocument
from loguru import logger

class EmbeddingRepository(BaseRepository):
    def __init__(self, db_password: str):
        super().__init__(db_password)
        self.model = EmbeddingDocument

    def save_embedding(self, embedding: List[EmbeddingDocument], session=None) -> None:
        if session:
            # Use the provided session
            session.add(embedding)
            session.flush()
        else:
            # Create a new session if none provided
            with self.session_scope() as session:
                session.add(embedding)
                session.flush()

    def get_embedding_by_id(self, vector_id: int) -> Optional[EmbeddingDocument]:
        with self.session_scope() as session:
            return session.query(self.model).filter(self.model.id == vector_id).first()

    def get_chunk_id_by_vector_id(self, vector_id: int) -> Optional[int]:
        with self.session_scope() as session:
            vector = session.query(self.model).filter(self.model.id == vector_id).first()
            return vector.chunk_id if vector else None

    def get_all_embeddings(self, session=None) -> List[EmbeddingDocument]:
        if session:
            return session.query(self.model).all()
        else:
            with self.session_scope() as session:
                return session.query(self.model).all()

    def get_chunk_id_by_embedding(self, embedding: List[float]) -> Optional[int]:
        with self.session_scope() as session:
            vector = session.query(self.model).filter(self.model.embedding == embedding).first()
            return vector.chunk_id if vector else None
        
    def get_all_tables(self):
        with self.session_scope() as session:
            return inspect(self.model).tables.keys()

    def save_all_embeddings(self, embeddings: List[EmbeddingDocument], session=None) -> None:
        if session:
            # Use the provided session
            session.add_all(embeddings)
            session.flush()
            session.commit()
        else:
            # Create a new session if none provided
            with self.session_scope() as session:
                session.add_all(embeddings)
                session.flush()
                session.commit()
