import pytest
from unittest.mock import Mock, patch
import numpy as np
from search_service.utils.helper import Helper
from search_service.utils.models import SearchResponse

@pytest.fixture
def mock_database():
    """Fixture to provide a mock database instance"""
    with patch('search_service.utils.helper.Database') as mock_db:
        yield mock_db

@pytest.fixture
def mock_embedding_generator():
    """Fixture to provide a mock embedding generator"""
    with patch('search_service.utils.helper.EmbeddingGenerator') as mock_gen:
        mock_instance = mock_gen.return_value
        mock_instance.embed_text.return_value = np.random.rand(768).tolist()
        yield mock_instance

@pytest.fixture
def mock_indexer():
    """Fixture to provide a mock indexer"""
    with patch('search_service.utils.helper.Indexer') as mock_idx:
        mock_instance = mock_idx.return_value
        mock_instance.search.return_value = [
            Mock(score=0.8, payload={'chunk_id': 1, 'document_id': 1}),
            Mock(score=0.7, payload={'chunk_id': 2, 'document_id': 1})
        ]
        yield mock_instance

@pytest.fixture
def mock_chunker_repository():
    """Fixture to provide a mock chunker repository"""
    with patch('search_service.utils.helper.ChunkerRepository') as mock_repo:
        mock_instance = mock_repo.return_value
        mock_instance.get_chunk_by_index.return_value = Mock(
            chunk_text="Test chunk text",
            document_id=1
        )
        yield mock_instance

@pytest.fixture
def mock_parser_repository():
    """Fixture to provide a mock parser repository"""
    with patch('search_service.utils.helper.ParserRepository') as mock_repo:
        mock_instance = mock_repo.return_value
        mock_instance.get_document_by_id.return_value = Mock(
            title="Test Document",
            path="/test/path",
            source="test_source"
        )
        yield mock_instance

def test_search_documents_basic(
    mock_database,
    mock_embedding_generator,
    mock_indexer,
    mock_chunker_repository,
    mock_parser_repository
):
    """Test basic search_documents functionality"""
    # Initialize helper
    helper = Helper()
    
    # Perform search
    results = helper.search_documents(
        query="test query",
        top_k=2,
        min_similarity=0.5,
        source_filter=None
    )
    
    # Verify results
    assert len(results) == 2
    assert isinstance(results[0], SearchResponse)
    assert results[0].similarity == 0.8
    assert results[0].chunk_text == "Test chunk text"
    assert results[0].document_title == "Test Document"
    assert results[0].document_path == "/test/path"
    assert results[0].document_source == "test_source"

def test_search_documents_with_source_filter(
    mock_database,
    mock_embedding_generator,
    mock_indexer,
    mock_chunker_repository,
    mock_parser_repository
):
    """Test search_documents with source filter"""
    # Initialize helper
    helper = Helper()
    
    # Perform search with source filter
    results = helper.search_documents(
        query="test query",
        top_k=2,
        min_similarity=0.5,
        source_filter="test_source"
    )
    
    # Verify results
    assert len(results) == 2
    assert all(result.document_source == "test_source" for result in results)

def test_search_documents_with_min_similarity(
    mock_database,
    mock_embedding_generator,
    mock_indexer,
    mock_chunker_repository,
    mock_parser_repository
):
    """Test search_documents with minimum similarity threshold"""
    # Initialize helper
    helper = Helper()
    
    # Perform search with high similarity threshold
    results = helper.search_documents(
        query="test query",
        top_k=2,
        min_similarity=0.9,  # Higher than our mock scores
        source_filter=None
    )
    
    # Verify no results due to high similarity threshold
    assert len(results) == 0

def test_search_documents_error_handling(
    mock_database,
    mock_embedding_generator,
    mock_indexer,
    mock_chunker_repository,
    mock_parser_repository
):
    """Test search_documents error handling"""
    # Make the indexer raise an exception
    mock_indexer.search.side_effect = Exception("Search failed")
    
    # Initialize helper
    helper = Helper()
    
    # Perform search and verify it raises the exception
    with pytest.raises(Exception) as exc_info:
        helper.search_documents(
            query="test query",
            top_k=2,
            min_similarity=0.5
        )
    
    assert str(exc_info.value) == "Search failed" 