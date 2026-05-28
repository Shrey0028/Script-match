"""Logging configuration for handwriting comparator."""

import logging
import sys
from pathlib import Path

def setup_logger(name, level=logging.INFO):
    """Setup logger with console handler."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    ch.setFormatter(formatter)
    
    # Add handler
    if not logger.handlers:
        logger.addHandler(ch)
    
    return logger

# Create module logger
logger = setup_logger(__name__)
