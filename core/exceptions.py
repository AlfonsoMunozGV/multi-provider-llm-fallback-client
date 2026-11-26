class LLMError(Exception):
    """Error base de nuestro cliente LLM."""


class RetryableLLMError(LLMError):
    """Error temporal que permite probar otro destino."""


class NonRetryableLLMError(LLMError):
    """Error que no debe provocar un fallback."""


class ConfigurationError(LLMError):
    """Error en la configuración del cliente."""

class FallbackExhaustedError(LLMError):
    """Todos los destinos disponibles han fallado."""