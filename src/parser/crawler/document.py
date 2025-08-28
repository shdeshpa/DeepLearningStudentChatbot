from dataclasses import dataclass, field
from typing import Dict, Optional
from datetime import datetime
from parser.db_models.parser_datamodel import Base, CrawledDocument, CrawledContent

@dataclass
class BaseDocument:
    """Base class for all document types."""
    title: str
    path: str
    source: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def validate(self) -> bool:
        """Basic validation for document attributes."""
        return bool(self.title and self.path and self.source)

    def to_db_model(self) -> CrawledDocument:
        """Convert document to database model."""
        model = CrawledDocument(
            title=self.title,
            path=self.path,
            source=self.source,
            created_at=self.created_at,
            updated_at=self.updated_at,
            content_type=self.content_type
        )
        return model
    
    def update_db_model(self, existing_model: CrawledDocument) -> CrawledDocument:
        """Update an existing database model with current document data."""
        existing_model.title = self.title
        existing_model.path = self.path
        existing_model.source = self.source
        existing_model.updated_at = datetime.now()
        return existing_model
        
    def list_columns(self) -> list:
        """Return a list of all column names in the document model."""
        return [column.name for column in CrawledDocument.__table__.columns]

@dataclass
class TextDocument(BaseDocument):
    """Document class for text-based content."""
    content: str = ""
    content_source: str = "original"
    content_type: str = "text"
    metadata: Dict[str, any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TextDocument':
        """Factory method to create document from dictionary."""
        return cls(
            title=data.get('title', ''),
            path=data.get('path', ''),
            source=data.get('source', ''),
            content=data.get('content', ''),
            content_source=data.get('content_source', 'original'),
            metadata=data.get('metadata', {})
        )

    def to_db_model(self) -> tuple[CrawledDocument, CrawledContent]:
        doc_model = super().to_db_model()
        content_model = CrawledContent(
            content=self.content,
            content_source=self.content_source,
            metadata=self.metadata
        )
        doc_model.content = content_model
        return doc_model, content_model
    
    def update_db_model(self, existing_model: CrawledDocument) -> tuple[CrawledDocument, CrawledContent]:
        """Update existing database models with current document data."""
        doc_model = super().update_db_model(existing_model)
        if doc_model.content:
            content_model = doc_model.content
            content_model.content = self.content
            content_model.metadata = self.metadata
            content_model.content_source = self.content_source
        else:
            content_model = CrawledContent(
                content=self.content,
                metadata=self.metadata,
                content_source=self.content_source
            )
            doc_model.content = content_model
        return doc_model, content_model    

@dataclass
class PDFDocument(BaseDocument):
    """Document class specifically for PDF files."""
    content: bytes = field(default_factory=bytes)
    content_type: str = "pdf"
    doc_meta: Dict[str, any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PDFDocument':
        """Factory method to create document from dictionary."""
        return cls(
            title=data.get('title', ''),
            path=data.get('path', ''),
            source=data.get('source', ''),
            content=data.get('content', b''),
            doc_meta=data.get('doc_meta', {})
        )

    def to_db_model(self) -> tuple[CrawledDocument, CrawledContent]:
        doc_model = super().to_db_model()
        content_model = CrawledContent(
            binary_content=self.content,
            content_source='original',
            doc_meta=self.doc_meta
        )
        doc_model.content = content_model
        return doc_model, content_model
    
    def update_db_model(self, existing_model: CrawledDocument) -> tuple[CrawledDocument, CrawledContent]:
        """Update existing database models with current document data."""
        doc_model = super().update_db_model(existing_model)
        if doc_model.content:
            content_model = doc_model.content
            content_model.binary_content = self.content
            content_model.metadata = self.metadata
            content_model.content_source = self.content_source
        else:
            content_model = CrawledContent(
                binary_content=self.content,
                metadata=self.metadata,
                content_source=self.content_source
            )
            doc_model.content = content_model
        return doc_model, content_model
