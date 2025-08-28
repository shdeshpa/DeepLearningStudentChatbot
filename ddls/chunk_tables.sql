USE ai_wisdom;

CREATE TABLE IF NOT EXISTS chunks (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    document_content_id BIGINT NOT NULL,
    chunk_text LONGTEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    chunk_type ENUM('original', 'semantic', 'qa', 'summary', 'rephrase', 'other') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_chunk_document_content_id
        FOREIGN KEY (document_content_id)
        REFERENCES document_contents(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);