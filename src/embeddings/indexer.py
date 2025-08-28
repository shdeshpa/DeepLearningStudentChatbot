from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams
import numpy as np
import json
from embeddings.db_models.embedding_datamodel import EmbeddingDocument
from loguru import logger

class Indexer:
    def __init__(self, collection_name: str = "sv_talk_embeddings", host: str = "localhost", port: int = 6333):
        self.collection_name = collection_name
        self.client = QdrantClient(host=host, port=port)
        self.dimension = 768  # Default dimension for all-mpnet-base-v2 model

    def _create_collection(self):
        """Helper method to create a Qdrant collection with the configured parameters."""
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=self.dimension, distance=Distance.COSINE)
        )
        logger.info(f"Created collection {self.collection_name}")

    def build_index(self, embedding_docs: list[EmbeddingDocument]):
        """
        Build a Qdrant collection and upload embeddings with metadata
        
        Args:
            embedding_docs: List of EmbeddingDocument objects
        """
        try:
            # Create collection if it doesn't exist
            collections = self.client.get_collections().collections
            collection_names = [collection.name for collection in collections]
            
            if self.collection_name not in collection_names:
                self._create_collection()
            else:
                # Delete existing collection to start fresh
                self.client.delete_collection(collection_name=self.collection_name)
                logger.info(f"Deleted existing collection {self.collection_name}")
                # Recreate the collection
                self._create_collection()
            
            # Prepare points for upload
            points = []
            for idx, doc in enumerate(embedding_docs):
                embedding_str = doc.embedding.decode('utf-8').strip('[]')
                embedding_list = [float(x.strip()) for x in embedding_str.split(',')]
                
                point = models.PointStruct(
                    id=idx,
                    vector=embedding_list,
                    payload={
                        "chunk_id": doc.chunk_id,
                        "document_id": doc.document_id,
                        "document_content_id": doc.document_content_id,
                        "created_at": doc.created_at.isoformat() if doc.created_at else None
                    }
                )
                points.append(point)
            
            # Upload points in batches
            batch_size = 100
            for i in range(0, len(points), batch_size):
                batch = points[i:i + batch_size]
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=batch
                )
                logger.info(f"Uploaded batch {i//batch_size + 1} of {(len(points) + batch_size - 1)//batch_size}")
            
            logger.info(f"Successfully uploaded {len(points)} embeddings to Qdrant")

        except Exception as e:
            logger.error(f"Error building index: {str(e)}")
            raise

    def search(self, query_vector: np.ndarray, k: int = 5) -> list:
        """
        Search for similar vectors in the Qdrant collection
        
        Args:
            query_vector: The query vector to search for
            k: Number of nearest neighbors to return
            
        Returns:
            List of search results with scores and metadata
        """
        try:
            # Ensure query vector is in the correct format
            if isinstance(query_vector, np.ndarray):
                query_vector = query_vector.tolist()
            
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=k
            )
            
            return search_results
            
        except Exception as e:
            logger.error(f"Error searching index: {str(e)}")
            raise
