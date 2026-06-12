#!/usr/bin/env python3
"""
Entry point script for running the AI Stylist Backend.
This script ensures proper imports by adding the current directory to the Python path.
"""
import os
import sys

# Add threading fix for CLIP/PyTorch (Must be before any imports!)
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OBJC_DISABLE_INITIALIZE_FORK_SAFETY"] = "YES"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["no_proxy"] = "*"

import uvicorn

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    # Run the application with explicit logging
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Changed to False - reload causes threading issues with ML models
        log_level="debug", 
        access_log=True  
    )