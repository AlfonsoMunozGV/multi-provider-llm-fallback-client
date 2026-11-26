import os

from adapters.anthropic_adapter import AnthropicAdapter
from adapters.openai_adapter import OpenAIAdapter
from core.exceptions import ConfigurationError

ADAPTER_REGISTRY = {
    "openai": OpenAIAdapter,
    "anthropic": AnthropicAdapter
}

class Router:
    """Resuelve modelos lógicos y construye/reutiliza adaptadores."""

    def __init__(self, config: dict):
        self.config = config
        self.logical_models = config.get("logical_models", {})
        self.destinations = config.get("destinations", {})
        self._adapters = {}

        if not isinstance(self.logical_models, dict) or not self.logical_models:
            raise ConfigurationError("'logical_models' debe ser un objeto JSON no vacío.")
        if not isinstance(self.destinations, dict) or not self.destinations:
            raise ConfigurationError("'destinations' debe ser un objeto JSON no vacío.")

        self._validate_config()

    def _validate_config(self):
        for logical_name, candidates in self.logical_models.items():
            if not isinstance(candidates, list) or not candidates:
                raise ConfigurationError(
                    f"El modelo lógico '{logical_name}' debe tener una lista de destinos no vacía."
                )

            for candidate in candidates:
                if not isinstance(candidate, dict):
                    raise ConfigurationError(
                        f"Cada destino de '{logical_name}' debe ser un objeto."
                    )
                destination_name = candidate.get("destination")
                model_name = candidate.get("model")

                if not destination_name or not model_name:
                    raise ConfigurationError(
                        f"Cada candidato de '{logical_name}' necesita 'destination' y 'model'."
                    )
                if destination_name not in self.destinations:
                    raise ConfigurationError(
                        f"El destino '{destination_name}' no está definido en 'destinations'."
                    )

                destination = self.destinations[destination_name]
                adapter_format = destination.get("format")
                if adapter_format not in ADAPTER_REGISTRY:
                    raise ConfigurationError(
                        f"Formato '{adapter_format}' no soportado en '{destination_name}'."
                    )
                if not destination.get("api_key_env") or not destination.get("base_url_env"):
                    raise ConfigurationError(
                        f"El destino '{destination_name}' debe definir api_key_env y base_url_env."
                    )

    def get_candidates(self, logical_model: str) -> list:
        try:
            return self.logical_models[logical_model]
        except KeyError as error:
            available = ", ".join(self.logical_models.keys())
            raise ConfigurationError(
                f"Modelo lógico desconocido: '{logical_model}'. Disponibles: {available}"
            ) from error

    def get_adapter(self, destination_name: str):
        if destination_name in self._adapters:
            return self._adapters[destination_name]

        try:
            destination = self.destinations[destination_name]
        except KeyError as error:
            raise ConfigurationError(
                f"Destino desconocido: '{destination_name}'."
            ) from error

        adapter_format = destination["format"]
        adapter_class = ADAPTER_REGISTRY[adapter_format]

        api_key_env = destination["api_key_env"]
        base_url_env = destination["base_url_env"]
        api_key = os.getenv(api_key_env)
        base_url = os.getenv(base_url_env)

        missing = [
            variable for variable, value in (
                (api_key_env, api_key),
                (base_url_env, base_url),
            )
            if not value
        ]
        if missing:
            raise ConfigurationError(
                "Faltan variables de entorno para "
                f"'{destination_name}': {', '.join(missing)}."
            )

        adapter = adapter_class(api_key=api_key, base_url=base_url)
        self._adapters[destination_name] = adapter
        return adapter