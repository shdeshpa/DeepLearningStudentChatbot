from __future__ import annotations
from sqlalchemy import Column, BigInteger, DateTime, LargeBinary, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from chunker.db_models.chunker_datamodel import ChunksDocument
from parser.db_models.parser_datamodel import CrawledContent, CrawledDocument
from common.base import Base

class EmbeddingDocument(Base):
    __tablename__ = 'vectors'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_id = Column(BigInteger, ForeignKey('documents.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=True)
    document_content_id = Column(BigInteger, ForeignKey('document_contents.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    chunk_id = Column(BigInteger, ForeignKey('chunks.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    embedding = Column(LargeBinary, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    chunk = relationship("ChunksDocument", backref="vectors")    
    document = relationship("CrawledDocument", backref="vectors")
    document_content = relationship("CrawledContent", backref="vectors")
    UniqueConstraint('document_content_id', 'chunk_id', name='unique_vector_doc_chunk_id')

    
