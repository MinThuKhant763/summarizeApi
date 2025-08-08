#!/usr/bin/env python3
"""
Simple PDF Summary Processing Script
"""

import os
from summary_processor import process_summary_files, delete_old_json_files

def main():
    """Process all JSON files in summaries directory"""
    
    # Process summary files
    process_summary_files()
    
    # Clean up old archived files
    archived_dir = os.path.join('summaries', 'archivedData')
    if os.path.exists(archived_dir):
        print("Cleaning old archived files...")
        delete_old_json_files(archived_dir, days_old=30)
    
    print("Processing complete!")

if __name__ == "__main__":
    main()