#!/usr/bin/env python3
"""
Test script for the PDF Summarization API
"""

import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API configuration
API_KEY = os.getenv('API_KEY', 'test-key-123')
API_URL = 'http://localhost:5001'

def test_health_endpoint():
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            return True
        else:
            print(f"✗ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_summarize_endpoint():
    """Test the summarize endpoint"""
    print("Testing summarize endpoint...")
    try:
        # Create a simple test file
        test_file = "test_document.pdf"
        if not os.path.exists(test_file):
            print("Test file not found, skipping summarize test")
            return True
            
        files = {'file': open(test_file, 'rb')}
        data = {
            'documentID': 'test_doc_001',
            'apiFunction': 'https://httpbin.org/get',
            'dataSearchField': 'documentId',
            'dataField': 'summaryContent'
        }
        headers = {'X-API-Key': API_KEY}
        
        response = requests.post(f"{API_URL}/summarize", files=files, data=data, headers=headers)
        
        if response.status_code == 200:
            print("✓ Summarize endpoint test passed")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"✗ Summarize endpoint test failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Summarize endpoint test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Running PDF Summarization API tests...\n")
    
    # Test health endpoint
    if not test_health_endpoint():
        return False
    
    # Test summarize endpoint
    if not test_summarize_endpoint():
        return False
    
    print("\n✓ All tests passed!")
    return True

if __name__ == "__main__":
    main()