#!/usr/bin/env python3
"""
Test Saving API for PDF Summarization Service
"""

import os
import json
from flask import Flask, request, jsonify
from datetime import datetime
from config import get_config

# Get configuration
config = get_config()

app = Flask(__name__)

# Ensure saved summaries directory exists
SAVED_SUMMARIES_DIR = os.path.join(config.OUTPUT_FOLDER, 'saved_summaries')
os.makedirs(SAVED_SUMMARIES_DIR, exist_ok=True)

def log_saving_api(message):
    """Log to saving_api.log with timestamp"""
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    log_file = os.path.join(config.LOG_FOLDER, 'saving_api.log')
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

@app.route('/save_summary', methods=['GET'])
def save_summary():
    """Endpoint to save summary data"""
    try:
        # Get parameters from query string
        document_id = request.args.get('documentId')
        summary_content = request.args.get('summaryContent')
        
        # Validate required parameters
        if not document_id or not summary_content:
            error_msg = "Missing required parameters: documentId and summaryContent"
            log_saving_api(f"Error: {error_msg}")
            return jsonify({"error": error_msg}), 400
        
        # Create data object
        data = {
            "documentId": document_id,
            "summaryContent": summary_content,
            "receivedAt": datetime.now().isoformat()
        }
        
        # Save to file
        filename = f"{document_id}_{int(datetime.now().timestamp())}.json"
        filepath = os.path.join(SAVED_SUMMARIES_DIR, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        
        success_msg = f"Successfully saved summary for document {document_id} to {filename}"
        log_saving_api(success_msg)
        
        return jsonify({
            "message": "Summary saved successfully",
            "documentId": document_id,
            "filename": filename
        }), 200
        
    except Exception as e:
        error_msg = f"Error saving summary: {str(e)}"
        log_saving_api(error_msg)
        return jsonify({"error": error_msg}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "saving-api",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/')
def home():
    """Home endpoint"""
    return """
    <h1>Test Saving API</h1>
    <p>Endpoints:</p>
    <ul>
        <li>GET /save_summary?documentId=<id>&summaryContent=<content> - Save summary data</li>
        <li>GET /health - Health check</li>
    </ul>
    """

if __name__ == '__main__':
    print("=== Test Saving API ===")
    print("Starting server on http://localhost:5002")
    app.run(host='127.0.0.1', port=5002, debug=config.DEBUG)