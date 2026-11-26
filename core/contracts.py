from abc import ABC, abstractmethod

from core.models import LLMResponse


class LLMClient(ABC):

    @abstractmethod
    def generate(
        self,
        model: str,
        prompt: str
    ) -> LLMResponse:
        pass


class ProviderAdapter(ABC):

    @abstractmethod
    def generate(
        self,
        model: str,
        prompt: str,
        destination: str
    ) -> LLMResponse:
        pass