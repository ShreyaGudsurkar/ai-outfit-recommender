import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("HUGGINGFACE_API_KEY")

if not api_key:
    print("No HUGGINGFACE_API_KEY found.")
    exit(1)

url = "https://router.huggingface.co/hf-inference/models/openai/clip-vit-base-patch32"
headers = {"Authorization": f"Bearer {api_key}"}

# 1x1 transparent pixel base64
b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="

payload = {
    "inputs": b64,
    "parameters": {"candidate_labels": ["blue shirt", "red pants"]}
}

try:
    res = requests.post(url, headers=headers, json=payload, timeout=10)
    print(f"HTTP STATUS: {res.status_code}")
    print(f"RAW JSON RESPONSE:\n{res.text}")
except Exception as e:
    print(f"Connection Exception: {e}")
