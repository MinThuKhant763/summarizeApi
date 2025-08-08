#!/usr/bin/env python3
"""
Unified PDF Summary Processing Module
"""

import os
import json
import requests
import time
from datetime import datetime
import shutil
import urllib.parse
from config import get_config

# Get configuration
config = get_config()

def log_incoming(message, log_file=None):
    """Log to incoming_cron.log with timestamp"""
    if log_file is None:
        log_file = os.path.join(config.LOG_FOLDER, 'incoming_cron.log')
    
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

def log_outgoing(message, log_file=None):
    """Log to outgoing_cron.log with timestamp"""
    if log_file is None:
        log_file = os.path.join(config.LOG_FOLDER, 'outgoing_cron.log')
    
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

def check_and_rename_log_file(log_file, backup_file):
    """
    Checks if a log file's size is greater than 500 KB and renames it if so.
    """
    # Prepend log folder to file paths
    log_file = os.path.join(config.LOG_FOLDER, log_file)
    backup_file = os.path.join(config.LOG_FOLDER, backup_file)
    
    # Set the size limit in bytes (500 KB)
    size_limit = 500 * 1024

    # Check if the log file exists
    if os.path.exists(log_file):
        # Get the file size
        file_size = os.path.getsize(log_file)

        # Check if the file size is greater than the limit
        if file_size > size_limit:
            try:
                os.rename(log_file, backup_file)
                log_outgoing(f"Successfully renamed '{log_file}' to '{backup_file}'.")
            except OSError as e:
                log_outgoing(f"Error renaming file: {e}")

def process_summary_files(summaries_dir=None, archived_dir=None):
    """
    Scan the summaries directory and process each JSON file
    """
    if summaries_dir is None:
        summaries_dir = config.OUTPUT_FOLDER
    
    if archived_dir is None:
        archived_dir = os.path.join(summaries_dir, 'archivedData')
    
    # Create archivedData directory if it doesn't exist
    os.makedirs(archived_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%d %b %Y %H:%M")
    log_outgoing(f"script started at {timestamp}")
    
    log_outgoing(f"Scanning directory: {summaries_dir} for JSON files.")
    
    # Check if the summaries directory exists
    if not os.path.isdir(summaries_dir):
        log_outgoing(f"Error: The path '{summaries_dir}' is not a valid directory.")
        return
    
    # Iterate through all files in the summaries directory
    for filename in os.listdir(summaries_dir):
        filepath = os.path.join(summaries_dir, filename)
        
        # Check if the file is a JSON file, not in archivedData, and not a directory
        if (os.path.isfile(filepath) and
            filename.lower().endswith('.json') and
            'archivedData' not in filepath):
            
            try:
                # Read the JSON file
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Log file content
                log_outgoing(f"File name: {filename}")
                log_outgoing(f"documentID: {data.get('documentID', 'N/A')}")
                log_outgoing(f"saveAPI: {data.get('apiFunction', 'N/A')}")
                log_outgoing(f"dataSearchField: {data.get('DataSearchField', 'N/A')}")
                log_outgoing(f"dataField: {data.get('DataField', 'N/A')}")
                
                # Extract required fields
                document_id = data.get('documentID')
                api_function = data.get('apiFunction')
                data_search_field = data.get('DataSearchField')
                data_field = data.get('DataField')
                summary = data.get('summary')
                
                # Validate required fields
                if not all([document_id, api_function, data_search_field, data_field, summary]):
                    log_outgoing(f"Skipping file {filename}: Missing required fields")
                    continue
                
                # Formulate the URL with proper URL encoding
                encoded_document_id = urllib.parse.quote(str(document_id))
                encoded_summary = urllib.parse.quote(str(summary))
                
                # Construct URL with query parameters
                url = f"{api_function}?{data_search_field}={encoded_document_id}&{data_field}={encoded_summary}"
                log_outgoing(f"saving url: {url}")
                
                log_outgoing(f"Processing file: {filename}")
                
                # Make the HTTP request
                try:
                    response = requests.get(url, timeout=30)
                    log_outgoing(f"saving call return '{response.status_code}. {response.reason}'")
                    
                    if response.status_code == 200:
                        log_outgoing(f"✓ Successfully processed {filename}")
                        
                        # Move file to archivedData directory
                        archived_filepath = os.path.join(archived_dir, filename)
                        shutil.move(filepath, archived_filepath)
                        log_outgoing(f"  Moved to: {archived_filepath}")
                    else:
                        log_outgoing(f"✗ API returned status {response.status_code} for {filename}")
                        
                except requests.exceptions.RequestException as e:
                    log_outgoing(f"✗ Error calling API for {filename}: {e}")
                    
            except json.JSONDecodeError as e:
                log_outgoing(f"Error reading JSON file '{filename}': {e}")
            except Exception as e:
                log_outgoing(f"Error processing file '{filename}': {e}")

def delete_old_json_files(directory_path, days_old=30):
    """
    Scans a directory for JSON files and deletes any that are older than a
    specified number of days.
    """
    # Calculate the timestamp for the cutoff date (30 days ago)
    cutoff_time = time.time() - (days_old * 24 * 60 * 60)
    log_incoming(f"Scanning directory: {directory_path} for JSON files older than {days_old} days.")
    
    # Check if the provided path is a valid directory
    if not os.path.isdir(directory_path):
        log_incoming(f"Error: The path '{directory_path}' is not a valid directory.")
        return
    
    # Iterate through all files in the directory
    for filename in os.listdir(directory_path):
        # Construct the full file path
        filepath = os.path.join(directory_path, filename)
        # Check if the file is a JSON file and not a directory
        if os.path.isfile(filepath) and filename.lower().endswith('.json'):
            try:
                # Get the creation time of the file
                file_creation_time = os.path.getctime(filepath)
                # Compare the file's creation time with the cutoff time
                if file_creation_time < cutoff_time:
                    # If the file is older than the cutoff, delete it
                    log_incoming(f"Deleting old file: {filepath}")
                    os.remove(filepath)
                else:
                    log_incoming(f"Keeping recent file: {filepath}")
            except OSError as e:
                # Handle potential errors, such as permission issues
                log_incoming(f"Error processing file '{filepath}': {e}")
        else:
            log_incoming(f"Skipping non-JSON file or directory: {filepath}")

def main():
    """
    Main function to run both processes
    """
    timestamp = datetime.now().strftime("%d %b %Y %H:%M")
    log_outgoing(f"=== Starting Summary Processing Job at {timestamp} ===")
    log_incoming(f"=== Starting Summary Processing Job at {timestamp} ===")
    
    # Process summary files
    process_summary_files()
    
    # Clean up old archived files
    archived_dir = os.path.join(config.OUTPUT_FOLDER, 'archivedData')
    if os.path.exists(archived_dir):
        log_incoming(f"=== Cleaning Archived Data ===")
        delete_old_json_files(archived_dir, days_old=30)
    else:
        log_incoming("Archived data directory does not exist yet.")
    
    # Check log file sizes
    check_and_rename_log_file('incoming_cron.log', 'incoming_cronBk.log')
    check_and_rename_log_file('outgoing_cron.log', 'outgoing_cronBk.log')
    
    timestamp = datetime.now().strftime("%d %b %Y %H:%M")
    log_outgoing(f"=== Job Completed at {timestamp} ===")
    log_incoming(f"=== Job Completed at {timestamp} ===")

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs(config.LOG_FOLDER, exist_ok=True)
    main()