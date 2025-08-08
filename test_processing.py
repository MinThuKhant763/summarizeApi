#!/usr/bin/env python3
"""
Test script to create sample JSON files for processing
"""

import os
import json
from datetime import datetime

def create_test_files():
    """Create sample JSON files for testing"""
    
    # Create directories
    os.makedirs('summaries', exist_ok=True)
    
    # Create test JSON files
    test_data = [
        {
            "documentID": "test_doc_001",
            "DataSearchField": "documentId",
            "DataField": "summaryContent",
            "apiFunction": "https://httpbin.org/get",
            "summary": "This is a test summary for document 1."
        },
        {
            "documentID": "test_doc_002",
            "DataSearchField": "docId",
            "DataField": "summaryText",
            "apiFunction": "https://httpbin.org/get",
            "summary": "This is a test summary for document 2 with more content."
        },
        {
            "documentID": "test_doc_003",
            "DataSearchField": "id",
            "DataField": "content",
            "apiFunction": "https://httpbin.org/get",
            "summary": "Short summary for document 3."
        }
    ]
    
    for i, data in enumerate(test_data, 1):
        filename = f"summaries/test_doc_00{i}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Created: {filename}")
    
    print("Test files created successfully!")

if __name__ == "__main__":
    create_test_files()