import os
import sys

# Mac fixes
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OBJC_DISABLE_INITIALIZE_FORK_SAFETY"] = "YES"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
from models.clothing_analyzer import ClothingAnalyzer

print("Loading ClothingAnalyzer...")
analyzer = ClothingAnalyzer()
print("Successfully loaded ClothingAnalyzer!")
