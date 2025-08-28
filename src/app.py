import os
os.environ["STREAMLIT_WATCHDOG_IGNORE_MODULES"] = "torch,torch.*"
os.environ["STREAMLIT_SERVER_MAX_UPLOAD_SIZE"] = "1000"

import streamlit as st
import requests
from typing import Optional
import uvicorn
from fastapi import FastAPI
import threading
from search_service.utils.helper import Helper
from loguru import logger

def run_api():
    """Run the FastAPI server in a separate thread"""
    try:
        # Import here to avoid file watcher issues
        from search_service.semantic_api import app as api_app
        logger.info("Starting API server on port 8000")
        uvicorn.run(api_app, host="0.0.0.0", port=8000)
    except Exception as e:
        logger.error(f"Failed to start API server: {str(e)}")

def search(query: str) -> list:
    """Call the semantic search API endpoint"""
    try:
        response = requests.post(
            "http://localhost:8000/search",
            json={
                "query": query,
                "top_k": 5,
                "min_similarity": 0.5,
                "source_filter": None
            }
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Search failed: {str(e)}")
        return []

def main():
    st.title("Phoenix Search Interface")
    
    # Start API server in a separate thread if not already running
    if 'api_thread' not in st.session_state:
        api_thread = threading.Thread(target=run_api, daemon=True)
        api_thread.start()
        st.session_state.api_thread = api_thread
    
    # Create search input box
    query = st.text_input("Enter your search query")
    
    # Add a search button
    if st.button("Search") and query:
        results = search(query)
        
        # Display results
        st.subheader("Search Results")
        
        if not results:
            st.warning("No results found")
        else:
            for result in results:
                logger.info(f"Result: {result}")
                # Create a title with similarity score
                title = f"{result['document_title']} (Similarity: {result.get('similarity', 'N/A'):.2f})"
                with st.expander(title):
                    # Display various fields from the result
                    if 'chunk_text' in result:
                        st.markdown("**Chunk Text:**")
                        st.write(result['chunk_text'])
                    
                    if 'document_source' and 'document_path' in result:
                        st.markdown("**Source:**")
                        st.write(result['document_path'])
                        st.write(result['document_source'])
                    

if __name__ == "__main__":
    main()