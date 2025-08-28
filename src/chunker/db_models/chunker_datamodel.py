from __future__ import annotations
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Enum, BigInteger
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from parser.db_models.parser_datamodel import CrawledContent
from common.base import Base

class ChunksDocument(Base):
    __tablename__ = 'chunks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_content_id = Column(BigInteger, ForeignKey('document_contents.id', ondelete='CASCADE', onupdate='CASCADE'))
    chunk_text = Column(LONGTEXT, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    chunk_type = Column(Enum('original', 'semantic', 'qa', 'summary', 'rephrase', 'other'), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    document_content = relationship("CrawledContent", backref="chunks", foreign_keys=[document_content_id])