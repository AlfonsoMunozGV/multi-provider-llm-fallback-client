from core.contracts import LLMClient


class Summarizer:

    def __init__(self, client: LLMClient):
        self.client = client

    def summarize(self, text: str, model: str = "rapido"):
        
        if (len(text) <= 0):
            return

        return self.client.generate(
            model=model,
            prompt=text
        )