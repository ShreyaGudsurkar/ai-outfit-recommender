#!/bin/bash
# MacOS specific fixes for PyTorch, ML libraries, and multi-threading errors
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
export KMP_DUPLICATE_LIB_OK=TRUE
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export TOKENIZERS_PARALLELISM=false

echo "Starting AI Stylist Backend with MacOS threading fixes enabled..."
python3 run.py
