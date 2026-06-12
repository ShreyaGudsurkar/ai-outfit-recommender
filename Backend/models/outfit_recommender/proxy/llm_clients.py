from .base_client import BaseLLMClient
from .huggingface_client import HuggingFaceClient
from .ollama_client import OllamaClient
from .openai_compatible_client import OpenAICompatibleClient

class LLMClientFactory:
    @staticmethod
    def get_client(api_type: str, model_name: str, api_url: str, api_key: str = None) -> BaseLLMClient:
        if api_type == "huggingface":
            return HuggingFaceClient(model_name=model_name, api_url=api_url, api_key=api_key)
        elif api_type == "ollama":
            return OllamaClient(model_name=model_name, api_url=api_url)
        elif api_type == "openai-compatible":
            return OpenAICompatibleClient(model_name=model_name, api_url=api_url, api_key=api_key)
        else:
            raise ValueError(f"Unsupported API type: {api_type}")
