from parser.crawler.crawler import Crawler
from parser.db_models.parser_datamodel import CrawledDocument, CrawledContent
from typing import List
import os
import re
from loguru import logger

class SVCrawler(Crawler):
    def __init__(self):
        super().__init__(
            base_url="https://www.sv-talks.com",
            source="sv_talks"
        )
        self.transcript_dir = "/tmp/data/only_transcript"

    def _extract_metadata(self, filename: str) -> dict:
        """Extract metadata from filename pattern: '2022 ML-400： Lab 2 - Universal Approximators, Linear Regression [MnXx32FBndQ]_transcript.txt'"""
        # Try pattern with year and course code first
        pattern = r'(\d{4})\s+(ML-?\d+)\s+(.*?)\s+\[([^\]]+)\]_transcript\.txt'
        match = re.match(pattern, filename)
        if match:
            year, course, title, video_id = match.groups()
            logger.info(f"year: {year}, course: {course}, title: {title}, video_id: {video_id}")
            return {
                'year': year,
                'course': course,
                'title': title.strip(),
                'video_id': video_id
            }
        
        # If that fails, try pattern without year and course code
        pattern = r'(.*?)\s+\[([^\]]+)\]_transcript\.txt'
        match = re.match(pattern, filename)
        if match:
            title, video_id = match.groups()
            return {
                'year': None,
                'course': None,
                'title': title.strip(),
                'video_id': video_id
            }
            
        return None

    def crawl(self) -> List[CrawledDocument]:
        """Process transcript files and return them as CrawledDocument objects"""
        documents = []
        
        if not os.path.exists(self.transcript_dir):
            logger.error(f"Transcript directory not found: {self.transcript_dir}")
            return documents

        for filename in os.listdir(self.transcript_dir):
            if not filename.endswith('_transcript.txt'):
                continue

            file_path = os.path.join(self.transcript_dir, filename)
            metadata = self._extract_metadata(filename)
            logger.info(f"metadata: {metadata}")
            if not metadata:
                logger.warning(f"Could not extract metadata from filename: {filename}")
                break

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Create CrawledDocument object
                doc = CrawledDocument(
                    title=metadata['title'],
                    path=f"youtube.com/watch?v={metadata['video_id']}",
                    source=self.source,
                    content_type='text'
                )
                
                # Create CrawledContent
                content_obj = CrawledContent(
                    content=content,
                    content_source='original',
                    doc_meta=metadata
                )
                doc.content = content_obj
                documents.append(doc)

                logger.info(f"Processed document: {filename}")

            except Exception as e:
                logger.error(f"Error processing file {filename}: {e}")
                continue

        return documents
