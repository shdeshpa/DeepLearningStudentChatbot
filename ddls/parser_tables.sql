USE ai_wisdom;
-- Base document table
CREATE TABLE documents (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(767) NOT NULL,
    path VARCHAR(500) NOT NULL, -- path to the document (e.g. 'youtube path, primary source path, etc.')
    source VARCHAR(50) NOT NULL, -- source of the document (e.g. 'sv_talks', 'deeplearning')
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    content_type ENUM('text', 'pdf') NOT NULL,
    UNIQUE INDEX idx_path (path),
    INDEX idx_title (title),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Document contents table
CREATE TABLE document_contents (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    document_id BIGINT NOT NULL,
    content_source VARCHAR(50) NOT NULL,
    content LONGTEXT,
    binary_content LONGBLOB,
    metadata JSON,
    
    -- Foreign key constraint
    CONSTRAINT fk_document_content
        FOREIGN KEY (document_id)
        REFERENCES documents(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
        
    -- Optional index on JSON metadata if you plan to query it
    INDEX idx_metadata ((CAST(metadata->>'$.type' AS CHAR(50))))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
