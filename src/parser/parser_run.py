from loguru import logger
from dotenv import load_dotenv
from parser.crawler.sv_crawler import SVCrawler
from parser.db_models.parsed_repository import ParserRepository
from parser.document_parser import DocumentParser
from common.database import Database
from config import DB_PASSWORD
import os
import logging
import sys

def main():
    # logger.remove()  # Remove default handler
    # logger.add(sys.stderr, level="DEBUG")  # Add handler with DEBUG level
    # # If docling uses standard logging, configure it as well
    # logging.basicConfig(level=logging.DEBUG)

    logger.info("Running document parser")
    if DB_PASSWORD is None:
        raise ValueError("DB_PASSWORD environment variable is not set")

    database = Database() # initialize the database

    # crawler = JMLRCrawler()
    # pdf_documents = crawler.crawl(24)  # 25 is the volume number
    crawler = SVCrawler()
    documents = crawler.crawl()
    repo = ParserRepository(database)
    parser = DocumentParser(documents, repo)
    parser.store_documents()
    parser.store_parsed_documents()

if __name__ == "__main__":
    main()
