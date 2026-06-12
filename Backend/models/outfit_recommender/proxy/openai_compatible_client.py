import requests
from .base_client import BaseLLMClient

class OpenAICompatibleClient(BaseLLMClient):
    def __init__(self, model_name: str, api_url: str, api_key: str):
        self.model_name = model_name
        self.api_url = api_url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    def call_api(self, prompt: str) -> str:
        payload = {
            "model": "gpt-5.1", 
            "messages": [
                {
                    "role": "system",
                    "content": "You are a fashion assistant that helps recommend outfits based on weather conditions.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.7,
            "max_completion_tokens": 600,
        }
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload)
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"].strip()
            else:
                error_msg = f"API call failed with status code {response.status_code}: {response.text}"
                print(error_msg)
                return f"Error generating recommendation: {error_msg}"
        except Exception as e:
            error_msg = f"Exception during API call: {str(e)}"
            print(error_msg)
            return f"Error generating recommendation: {error_msg}"
