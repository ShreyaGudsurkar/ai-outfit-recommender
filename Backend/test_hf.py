import os
import requests
import base64

API_URL = "https://router.huggingface.co/models/openai/clip-vit-base-patch32"
api_key = os.getenv("HUGGINGFACE_API_KEY", "")

headers = {"Authorization": f"Bearer {api_key}"}

# create a dummy image
from PIL import Image
import io
img = Image.new('RGB', (100, 100), color = 'red')
img_byte_arr = io.BytesIO()
img.save(img_byte_arr, format='JPEG')
img_bytes = img_byte_arr.getvalue()
img_b64 = base64.b64encode(img_bytes).decode('utf-8')

payload = {
    "inputs": img_b64,
    "parameters": {"candidate_labels": ["red shirt", "blue pants"]}
}

try:
    response = requests.post(API_URL, headers=headers, json=payload)
    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())
except Exception as e:
    print("ERROR:", e)
