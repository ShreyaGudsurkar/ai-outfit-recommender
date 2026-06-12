from abc import ABC, abstractmethod

class BaseLLMClient(ABC):
    @abstractmethod
    def call_api(self, prompt: str) -> str:
        """Sends prompt to the LLM and returns the text response."""
        pass
