from sqlalchemy import create_engine, Column, Integer, String, DateTime, Enum, LargeBinary, Text, JSON, ForeignKey, func, BigInteger
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from dataclasses import dataclass, field
from datetime import datetime
from common.base import Base

class CrawledDocument(Base):
    __tablename__ = 'documents'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(767), nullable=False)
    path = Column(String(500), nullable=False, unique=True)
    source = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    content_type = Column(Enum('text', 'pdf'), nullable=False)
    content = relationship("CrawledContent", uselist=False, cascade="all, delete-orphan", single_parent=True, back_populates="document")

class CrawledContent(Base):
    __tablename__ = 'document_contents'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_id = Column(BigInteger, ForeignKey('documents.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    content = Column(LONGTEXT)
    content_source = Column(String(50), nullable=False)
    binary_content = Column(LargeBinary)
    doc_meta = Column('metadata', JSON, key = "doc_meta")
    
    document = relationship("CrawledDocument", back_populates="content")

