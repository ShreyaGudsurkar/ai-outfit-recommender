import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("HUGGINGFACE_API_KEY")
headers = {"Authorization": f"Bearer {api_key}"}
payload = {"inputs": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=", "parameters": {"candidate_labels": ["a", "b"]}}

endpoints = [
    "https://api-inference.huggingface.co/models/openai/clip-vit-base-patch32",
    "https://router.huggingface.co/hf-inference/models/openai/clip-vit-base-patch32",
    "https://router.huggingface.co/models/openai/clip-vit-base-patch32",
    "https://router.huggingface.co/hf-inference/models/laion/CLIP-ViT-B-32-laion2B-s34B-b79K",
    "https://router.huggingface.co/models/laion/CLIP-ViT-B-32-laion2B-s34B-b79K",
    "https://api-inference.huggingface.co/models/facebook/metaclip-h14-full"
]

for url in endpoints:
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=5)
        print(f"{url} -> {res.status_code}: {res.text[:100]}")
    except Exception as e:
        print(f"{url} -> Error: {e}")
