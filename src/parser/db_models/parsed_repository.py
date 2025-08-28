from sqlalchemy import inspect
from sqlalchemy.orm import Session
from common.base_repository import BaseRepository
from parser.db_models.parser_datamodel import CrawledDocument, CrawledContent

class ParserRepository(BaseRepository):
    def __init__(self, database):
        super().__init__(database)
        self.document_model = CrawledDocument

    def save_document(self, document):
        with self.session_scope() as session:
            if isinstance(document, CrawledDocument):
                existing_doc = session.query(CrawledDocument).filter(CrawledDocument.path == document.path).first()
                if existing_doc:
                   pass
                else:
                    session.add(document)
            else:
                raise ValueError(f"Unsupported document type: {type(document)}")
   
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
    
    def get_document_by_id(self, document_id: int, session: Session = None) -> CrawledDocument:
        if session is None:
            with self.session_scope() as session:
                return session.query(self.document_model).filter(self.document_model.id == document_id).first()
        else:
            return session.query(self.document_model).filter(self.document_model.id == document_id).first()
            
            