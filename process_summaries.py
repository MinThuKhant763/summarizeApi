#!/usr/bin/env python3
"""
PDF Summary Processing Script
"""

import os
from summary_processor import process_summary_files, delete_old_json_files, check_and_rename_log_file

def main():
    """
    Main function to run both processes
    """
    # Process summary files
    process_summary_files()
    
    # Clean up old archived files
    archived_dir = os.path.join('summaries', 'archivedData')
    if os.path.exists(archived_dir):
        print("=== Cleaning Archived Data ===")
        delete_old_json_files(archived_dir, days_old=30)
    else:
        print("Archived data directory does not exist yet.")
    
    # Check log file sizes
    check_and_rename_log_file('logs/incoming_cron.log', 'logs/incoming_cronBk.log')
    check_and_rename_log_file('logs/outgoing_cron.log', 'logs/outgoing_cronBk.log')
    
    print("=== Job Completed ===")

# For running as a standalone script
if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    main()