from core.contracts import LLMClient
from core.exceptions import (
    FallbackExhaustedError,
    NonRetryableLLMError,
    RetryableLLMError,
)


class ConfigurableLLMClient(LLMClient):
    """Cliente de aplicación que aplica el orden y la política de fallback."""

    def __init__(self, router):
        self.router = router

    def generate(self, model: str, prompt: str):
        candidates = self.router.get_candidates(model)
        temporary_errors = []

        for candidate in candidates:
            destination_name = candidate["destination"]
            real_model = candidate["model"]
            adapter = self.router.get_adapter(destination_name)

            try:
                return adapter.generate(
                    model=real_model,
                    prompt=prompt,
                    destination=destination_name,
                )
            except RetryableLLMError as error:
                temporary_errors.append(
                    f"{destination_name}/{real_model}: {error}"
                )
                continue
            except NonRetryableLLMError:
                # Una petición inválida o un problema permanente no mejora
                raise

        details = "; ".join(temporary_errors) or "No se pudo completar ninguna llamada."
        raise FallbackExhaustedError(
            f"Todos los destinos configurados para '{model}' han fallado. {details}"
        )
