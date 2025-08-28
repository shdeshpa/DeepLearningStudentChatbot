from typing import List
from sentence_transformers import SentenceTransformer
from chunker.db_models.chunker_repository import ChunkerRepository
from embeddings.db_models.embedding_repository import EmbeddingRepository
from embeddings.db_models.embedding_datamodel import EmbeddingDocument
from common.database import Database
import torch
from loguru import logger
import json
from concurrent.futures import ThreadPoolExecutor
import queue
import threading
import time
from functools import wraps
from contextlib import contextmanager

class EmbeddingGenerator:
    def __init__(self, database: Database):
        self.model = SentenceTransformer('all-mpnet-base-v2', device='cuda')
        self.database = database
        self.chunker_repository = ChunkerRepository(database)
        self.embedding_repository = EmbeddingRepository(database)
        self.embedding_queue = queue.Queue(maxsize=5000)
        self.stop_event = threading.Event()
        self.counter = 0

    @contextmanager
    def get_session(self):
        session = self.database.get_session()
        try:
            yield session
        finally:
            session.close()

    def timer(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.perf_counter()
            result = func(*args, **kwargs)
            end_time = time.perf_counter()
            duration_minutes = (end_time - start_time) / 60
            logger.info(f"Function {func.__name__} took {duration_minutes:.2f} minutes")
            return result
        return wrapper    

    def db_writer_worker(self, embedding_queue, stop_event, batch_size):
        """Consumer thread that batches and saves embeddings"""
        current_batch = []
        logger.info("Starting DB writer worker")
        
        while not stop_event.is_set() or not embedding_queue.empty():
            try:
                embedding_doc = embedding_queue.get_nowait()
                current_batch.append(embedding_doc)
                
                if len(current_batch) >= batch_size:
                    save_batch = current_batch.copy()
                    current_batch.clear()
                    with self.get_session() as session:
                        self.embedding_repository.save_all_embeddings(save_batch, session)
                    logger.info(f"Saved batch of {len(save_batch)} embeddings") 
                    
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error in DB writer worker: {e}")
                continue

            if not current_batch:
                time.sleep(0.1)

        # Save remaining items
        if current_batch:
            with self.get_session() as session:
                self.embedding_repository.save_all_embeddings(current_batch, session)
            logger.info(f"Saved final batch of {len(current_batch)} embeddings")

    def embed_text(self, text: str) -> List[float]:
        """Generates an embedding vector for a given text."""
        with torch.no_grad():
            embedding = self.model.encode(text, convert_to_tensor=True)
            embedding = embedding.cpu().numpy().tolist()
        return embedding

    def embed_chunk(self, chunk):    
        self.counter += 1
        embedding_vector = self.embed_text(chunk["chunk_text"])
        embedding_bytes = json.dumps(embedding_vector).encode('utf-8')
        
        with self.get_session() as session:
            document_content = self.chunker_repository.get_document_content_by_id(chunk["document_content_id"], session)
            document_id = document_content.document_id if document_content else None
            
            embedding_doc = EmbeddingDocument(
                document_id=document_id,
                chunk_id=chunk["chunk_id"],
                document_content_id=chunk["document_content_id"],
                embedding=embedding_bytes 
            )
            
            if (self.counter // 1000) * 1000 == self.counter:
                logger.info(f"Embedding text {self.counter} done")
                logger.info(f"Chunk {chunk['chunk_id']} for document content {chunk['document_content_id']} has been embedded")
            return embedding_doc

    @timer
    def process_and_store_embeddings(self, database, num_threads):
        chunks = self.chunker_repository.get_all_chunks()
        logger.info(f"Found {len(chunks)} chunks to embed")
        
        batch_size = 100 
        writer_thread = threading.Thread(target=self.db_writer_worker, args=(self.embedding_queue, self.stop_event, batch_size))
        writer_thread.start()       

        try:
            with ThreadPoolExecutor(max_workers=num_threads) as executor:
                futures = []
                for chunk in chunks:
                    future = executor.submit(self.embed_chunk, chunk)
                    future.add_done_callback(lambda future: self.embedding_queue.put(future.result()))
                    futures.append(future)
            
                while not all(future.done() for future in futures):
                    logger.info(f"Progress: {self.embedding_queue.qsize()} embeddings queued")
                    time.sleep(10)
        
        finally:
            logger.info("Stopping writer thread")
            self.stop_event.set()
            writer_thread.join()
        
        logger.info("All embeddings generated and stored successfully.")

    def read_embeddings(self) -> List[EmbeddingDocument]:
        with self.get_session() as session:
            return self.embedding_repository.get_all_embeddings(session=session)    
