import os
from loguru import logger
from dotenv import load_dotenv
from chonkie import SemanticChunker
from chonkie.embeddings import Model2VecEmbeddings

from common.database import Database
from chunker.document_chunker import Chunker
from chunker.db_models.chunker_repository import ChunkerRepository
from parser.db_models.parsed_repository import ParserRepository
from parser.db_models.parser_datamodel import CrawledDocument

def main():
    # Validate environment setup
    if os.getenv("DB_PASSWORD") is None or len(os.getenv("DB_PASSWORD")) <= 7:
        logger.error("DB_PASSWORD is not set in the environment variables, please export DB_PASSWORD=<password>")
        return    

    # Load environment variables
    load_dotenv()

    # Initialize semantic chunker with configuration
    embedding_model = Model2VecEmbeddings("minishlab/potion-base-8M")
    chunker_model = SemanticChunker(
        embedding_model=embedding_model,     # Default model
        threshold=0.5,                       # Similarity threshold (0-1) or (1-100) or "auto"
        chunk_size=250,                      # Maximum tokens per chunk
        min_sentences=1                      # Initial sentences per chunk
    )    
    
    # Initialize database and repositories
    database = Database()
    chunker_repository = ChunkerRepository(database)
    parser_repository = ParserRepository(database)
    
    # Initialize document chunker
    chunker = Chunker(database, chunker_repository)
    
    # Process documents within the same session
    with parser_repository.session_scope() as session:
        documents = session.query(CrawledDocument).all()
        
        if not documents:
            logger.warning("No documents found in the database")
            return
            
        logger.info(f"Found {len(documents)} documents")
        
        # Process documents within the session
        chunker.create_chunks(documents, chunker_model)
        logger.info("Successfully created chunks for all documents")

if __name__ == "__main__":
    main()