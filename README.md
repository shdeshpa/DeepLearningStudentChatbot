## Semantic Search

### Parser

The parser is a module that parses the documents and stores the docling parsed documents in the database.
To run the parser, run the following command from the cursor ide:

```bash
# Go to the src/parser directory
# Ensure uv is setup and DB_PASSWORD is set in the environment variables
parser_run.py
```
You will see sample output like this:

```bash
2025-02-19 09:49:02.659 | INFO     | __main__:main:10 - Running document parser
2025-02-19 09:49:02.659 | INFO     | parser.document_crawler:__init__:25 - JMLR crawler initialized
2025-02-19 09:49:02.659 | INFO     | parser.document_crawler:crawl_volume:39 - Crawling volume 25
2025-02-19 09:49:02.941 | INFO     | parser.document_crawler:crawl_volume:53 - Extracted paper info for On Truthing Issues in Supervised Classification
2025-02-19 09:49:02.941 | INFO     | parser.document_crawler:crawl_volume:62 - Found 1 papers in volume 25
2025-02-19 09:49:02.941 | INFO     | parser.document_parser:__init__:18 - Document parser initialized
```
The crawled data is stored in `phoenix.documents` table.
The parsed data is stored in `phoenix.parsed_documents` table.
Schema for the tables are in the `ddls/parser_tables.sql` file.

### Chunker

The chunker is a module that creates chunks of the parsed documents and stores the chunks in the database.
To run the chunker, run the following command from the cursor ide:

```bash
chunker_run.py
```

You will see sample output like this:

```bash
2025-03-04 00:18:26.470 | INFO     | common.database:__init__:19 - Database session with phoenix created
2025-03-04 00:18:26.510 | INFO     | __main__:main:47 - Found 5 parsed documents
2025-03-04 00:18:28.538 | INFO     | __main__:main:51 - Successfully created chunks for all documents
```
The chunks are stored in `phoenix.chunks` table.
Schema for the tables are in the `ddls/chunker_tables.sql` file.

### Embeddings

The embeddings are a module that creates embeddings of the chunks and stores the embeddings in the database.
To run the embeddings, run the following command from the cursor ide:

```bash
embedder_run.py
```

You will see sample output like this:

```bash   
2025-03-04 22:23:14.301 | INFO     | common.database:__init__:19 - Database session with phoenix created
2025-03-04 22:23:14.301 | INFO     | embeddings.embedding_generator:process_and_store_embeddings:38 - Chunk 0 has been embedded
2025-03-04 22:23:14.301 | INFO     | embeddings.embedding_generator:process_and_store_embeddings:38 - Chunk 1 has been embedded
2025-03-04 22:23:14.301 | INFO     | embeddings.embedding_generator:process_and_store_embeddings:38 - Chunk 2 has been embedded
2025-03-04 22:23:14.301 | INFO     | embeddings.embedding_generator:process_and_store_embeddings:38 - Chunk 3 has been embedded
2025-03-04 22:23:14.301 | INFO     | embeddings.embedding_generator:process_and_store_embeddings:38 - Chunk 4 has been embedded
2025-03-06 01:13:26.169 | INFO     | embeddings.embedding_generator:process_and_store_embeddings:47 - All embeddings generated and stored successfully.
2025-03-06 01:13:26.611 | INFO     | embeddings.indexer:build_index:47 - Successfully uploaded embeddings to Qdrant
```
The embeddings are stored in `phoenix.vectors` table.
The vector search is powered by Qdrant, which stores the vectors in a collection named "documents".
Schema for the tables are in the `ddls/embedding_tables.sql` file.
You can view `http://deepseek:6333/dashboard` in the Qdrant Console


### Search Service

The search service is a module that searches the database for the most similar chunks to a given query.
To run the search service, run the following command from the cursor ide:

```bash
# To start search service
uvicorn src.search_service.semantic_api:app --reload

# Search documents
curl -X POST "http://localhost:8000/search" \
     -H "Content-Type: application/json" \
     -d '{"query": "your search query", "top_k": 5, "min_similarity": 0.5}'

# Get available sources
curl "http://localhost:8000/sources"

# Health check
curl "http://localhost:8000/health"
```

### Streamlit App

To run the streamlit app, run the following command from the cursor ide:

```bash
streamlit run src/app.py
```

### Configuration

The configuration is in the `config.py` file.
The configuration variables are:
- `DB_PASSWORD`: The password for the database.
- `EMBEDDING_MODEL`: The embedding model to use.
- `TOP_K`: The number of results to return.
- `MIN_SIMILARITY`: The minimum similarity threshold.
