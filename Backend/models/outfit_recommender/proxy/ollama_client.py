import requests
from .base_client import BaseLLMClient

class OllamaClient(BaseLLMClient):
    def __init__(self, model_name: str, api_url: str):
        self.model_name = model_name
        self.api_url = api_url
        self.headers = {"Content-Type": "application/json"}

    def call_api(self, prompt: str) -> str:
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.7,
            "top_p": 0.9,
            "max_tokens": 600,
        }
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload)
            if response.status_code == 200:
                return response.json()["response"].strip()
            else:
                error_msg = f"API call failed with status code {response.status_code}: {response.text}"
                print(error_msg)
                return f"Error generating recommendation: {error_msg}"
        except Exception as e:
            error_msg = f"Exception during API call: {str(e)}"
            print(error_msg)
            return f"Error generating recommendation: {error_msg}"
