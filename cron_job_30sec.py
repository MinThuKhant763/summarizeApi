#!/usr/bin/env python3
"""
Cron Job Script to Process PDF Summaries Every 30 Seconds
"""

import time
import os
from datetime import datetime
from summary_processor import process_summary_files, delete_old_json_files, check_and_rename_log_file
from config import get_config

# Get configuration
config = get_config()

def log_cron_job(message):
    """Log to cron_job.log with timestamp"""
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    log_file = os.path.join(config.LOG_FOLDER, 'cron_job.log')
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

def main():
    """Main function to run the cron job"""
    log_cron_job("=== Starting 30-second Cron Job ===")
    print("=== Starting 30-second Cron Job ===")
    
    try:
        while True:
            timestamp = datetime.now().strftime("%d %b %Y, %H:%M:%S")
            log_cron_job(f"Running summary processing job at {timestamp}")
            print(f"Running summary processing job at {timestamp}")
            
            # Process summary files
            process_summary_files()
            
            # Clean up old archived files (once per hour)
            current_minute = datetime.now().minute
            if current_minute == 0:  # Run cleanup at the top of each hour
                archived_dir = os.path.join(config.OUTPUT_FOLDER, 'archivedData')
                if os.path.exists(archived_dir):
                    log_cron_job("Cleaning old archived files...")
                    print("Cleaning old archived files...")
                    delete_old_json_files(archived_dir, days_old=30)
            
            # Check log file sizes
            check_and_rename_log_file('incoming_cron.log', 'incoming_cronBk.log')
            check_and_rename_log_file('outgoing_cron.log', 'outgoing_cronBk.log')
            
            log_cron_job("Processing complete. Waiting 30 seconds...")
            print("Processing complete. Waiting 30 seconds...")
            
            # Wait for 30 seconds
            time.sleep(30)
            
    except KeyboardInterrupt:
        log_cron_job("Cron job interrupted by user")
        print("\nCron job interrupted by user")
    except Exception as e:
        error_msg = f"Error in cron job: {str(e)}"
        log_cron_job(error_msg)
        print(error_msg)

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs(config.LOG_FOLDER, exist_ok=True)
    main()