#!/usr/bin/env python3
"""
Setup script to create log directories and initial log files
"""

import os
import logging
from datetime import datetime
from config import get_config

def setup_logging():
    """Create log directories and initial log files"""
    
    # Get configuration
    config = get_config()
    
    # Create logs directory
    os.makedirs(config.LOG_FOLDER, exist_ok=True)
    
    # Create initial log files if they don't exist
    log_files = [
        f'{config.LOG_FOLDER}/incoming.log',
        f'{config.LOG_FOLDER}/outgoing.log',
        f'{config.LOG_FOLDER}/incoming_cron.log',
        f'{config.LOG_FOLDER}/outgoing_cron.log',
        f'{config.LOG_FOLDER}/saving_api.log',
        f'{config.LOG_FOLDER}/cron_job.log'
    ]
    
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
    
    for log_file in log_files:
        if not os.path.exists(log_file):
            with open(log_file, 'w') as f:
                f.write(f"=== Log file created at {timestamp} ===\n")
            print(f"Created: {log_file}")
        else:
            # Add a new entry to existing log files
            with open(log_file, 'a') as f:
                f.write(f"\n=== Logging session started at {timestamp} ===\n")
    
    print("Logging setup complete!")

def setup_python_logging():
    """Setup Python logging configuration"""
    config = get_config()
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'{config.LOG_FOLDER}/app.log'),
            logging.StreamHandler()
        ]
    )
    
    # Create logger for the application
    logger = logging.getLogger('pdf_summary_api')
    logger.info("Application logging initialized")
    
    return logger

if __name__ == "__main__":
    setup_logging()