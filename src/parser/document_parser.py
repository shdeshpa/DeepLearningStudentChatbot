import io
from typing import List
from loguru import logger
import torch
from parser.db_models.parser_datamodel import CrawledDocument
from docling.datamodel.base_models import InputFormat, DocumentStream
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode, AcceleratorOptions
from parser.db_models.parser_datamodel import CrawledDocument, CrawledContent
from parser.db_models.parsed_repository import ParserRepository

class DocumentParser:
    def __init__(self, documents: List[CrawledDocument], parser_repository: ParserRepository):
        """Initialize the document parser with a document store."""
        self.documents = documents
        self.parser_repository = parser_repository
        logger.info("Document parser initialized")
        logger.info(f"documents[0].title: {self.documents[0].title}")

    def store_documents(self):
        """Store all documents in the database."""
        try:
            count = 0
            for doc in self.documents:
                try:
                    # Create CrawledDocument
                    crawled_doc = CrawledDocument(
                        title=doc.title,
                        path=doc.path,
                        source=doc.source,
                        content_type=doc.content_type
                    )

                    # Create CrawledContent
                    content = CrawledContent(
                        content=doc.content.content,
                        content_source='original',
                        doc_meta=doc.content.doc_meta
                    )
                    crawled_doc.content = content

                    # Save to database
                    self.parser_repository.save_document(crawled_doc)
                    logger.info(f"Stored document: {doc.title}")
                    count += 1
                except Exception as e:
                    logger.error(f"Error storing document {doc.title}: {str(e)}")
                    continue

            logger.info(f"Successfully stored {count} documents")
        except Exception as e:
            logger.error(f"Error in store_documents: {str(e)}")
            raise

    def store_parsed_documents(self):
        """Store the parsed document content in the database."""
        logger.info("inside store...")
        try:
            for doc in self.documents:
                try:
                    if doc.content_type == 'pdf':
                        docstream_content = DocumentStream(name=doc.path, stream=io.BytesIO(doc.content), format=InputFormat.PDF)
                        pipeline_options = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
                        pipeline_options.table_structure_options.mode = TableFormerMode.ACCURATE
                        pipeline_options.accelerator_options = AcceleratorOptions(device='cuda')
                        converter = DocumentConverter(
                            allowed_formats=[InputFormat.PDF], 
                            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)}
                        )
                        result = converter.convert(docstream_content)
                        parsed_content = result.document.export_to_markdown()
                        logger.info(f"parsed_content writing to db for doc: {doc.title}...")
                        
                        # Create CrawledDocument
                        crawled_doc = CrawledDocument(
                            title=doc.title,
                            path=doc.path,
                            source=doc.source,
                            content_type=doc.content_type
                        )

                        # Create CrawledContent with parsed content
                        content = CrawledContent(
                            content=parsed_content,
                            content_source='original',
                            doc_meta=doc.doc_meta
                        )
                        crawled_doc.content = content

                        # Save to database
                        self.parser_repository.save_document(crawled_doc)
                        logger.info(f"Stored parsed document: {doc.title}")
                except Exception as e:
                    logger.error(f"Error storing parsed document {doc.title}: {str(e)}")
                    continue

            logger.info(f"Successfully stored {len(self.documents)} parsed documents")
        except Exception as e:
            logger.error(f"Error in store_parsed_documents: {str(e)}")
            raise