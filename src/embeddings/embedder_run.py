from embeddings.embedding_generator import EmbeddingGenerator
from common.base_repository import BaseRepository
from embeddings.indexer import Indexer
from dotenv import load_dotenv
from config import DB_PASSWORD
from common.database import Database
from loguru import logger

def main():
    load_dotenv()
    
    if DB_PASSWORD is None:
        print("DB_PASSWORD environment variable not set or invalid")
        return
    database = Database()
    base_repo = BaseRepository(database)
    generator = EmbeddingGenerator(database)

    # Initialize Qdrant indexer with pheonix-qdrant instance
    indexer = Indexer(
        collection_name="sv_talk_embeddings",
        host="localhost",  # Since it's running on the same machine
        port=6333  # Default Qdrant port
    )
    
    num_threads = 10   
    with base_repo.session_scope() as session:
        # generator.process_and_store_embeddings(database, num_threads)     
        embeddings_docs = generator.read_embeddings()
        indexer.build_index(embeddings_docs)

if __name__ == "__main__":
    main() 