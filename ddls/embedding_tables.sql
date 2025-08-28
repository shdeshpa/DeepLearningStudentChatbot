USE ai_wisdom;

CREATE TABLE IF NOT EXISTS vectors (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    document_id BIGINT, -- references documents(id)
    document_content_id BIGINT, -- references document_contents(id)
    chunk_id BIGINT, -- references chunks(id)
    embedding BLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_vector_document_id
        FOREIGN KEY (document_id)
        REFERENCES documents(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_vector_document_content_id
        FOREIGN KEY (document_content_id)
        REFERENCES document_contents(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_vector_chunk_id
        FOREIGN KEY (chunk_id)
        REFERENCES chunks(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT unique_vector_doc_chunk_id
        UNIQUE (document_content_id, chunk_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;