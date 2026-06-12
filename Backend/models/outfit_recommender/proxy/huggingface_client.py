import requests
from .base_client import BaseLLMClient

class HuggingFaceClient(BaseLLMClient):
    def __init__(self, model_name: str, api_url: str, api_key: str):
        self.model_name = model_name
        self.api_url = api_url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    def call_api(self, prompt: str) -> str:
        models_to_try = [
            self.model_name,
            "meta-llama/Llama-3.1-8B-Instruct",
            "Qwen/Qwen2.5-72B-Instruct"
        ]
        models_to_try = list(dict.fromkeys(models_to_try))

        for model in models_to_try:
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a professional fashion stylist. Recommend a single outfit based on wardrobe and weather in valid JSON.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.7,
                "max_tokens": 700,
                "top_p": 0.9,
            }

            try:
                print(f"📡 Pinging LLM Cluster ({model})...")
                response = requests.post(
                    self.api_url, headers=self.headers, json=payload, timeout=40
                )

                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"].strip()
                    if content:
                        print(f"   ✅ SUCCESS: {model} responded!")
                        return content
                
                print(f"   ↳ ❌ Attempt Failed: Status {response.status_code}")
            except Exception as e:
                print(f"   ↳ ❌ Network Error for {model}: {e}")

        return "Error generating recommendation: All LLM clusters are currently offline."
