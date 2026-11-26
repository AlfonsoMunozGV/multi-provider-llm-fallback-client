# Cliente LLM multimodelo con routing y fallback

Pequeño framework en Python para invocar modelos de lenguaje mediante alias lógicos (`rapido`, `potente`), aislando cada proveedor tras una interfaz común y aplicando *fallback* automático ante fallos temporales.

## Características

- **Contratos desacoplados:** `LLMClient` para la capa de aplicación y `ProviderAdapter` para traducir cada proveedor hacia `LLMResponse`.
- **Routing por modelo lógico:** Resolución de candidatos y validación de configuración en `core/router.py`.
- **Política de fallback:** `ConfigurableLLMClient` reintenta en el siguiente destino ante `RetryableLLMError` (timeouts, errores de red, `429` o `5xx`) y propaga de inmediato `NonRetryableLLMError` (por ejemplo, `400`).
- **Adaptadores incluidos:** OpenAI y Anthropic con `max_retries=0` y `timeout=30.0` en el SDK para controlar los reintentos desde el cliente.

## Estructura del proyecto

- `main.py`: *Composition Root* y CLI (`--model` y texto por argumento o entrada estándar).
- `core/`: contratos (`contracts.py`), modelo normalizado (`models.py`), excepciones (`exceptions.py`), `Router` y `ConfigurableLLMClient`.
- `adapters/`: implementaciones para OpenAI (`openai_adapter.py`) y Anthropic (`anthropic_adapter.py`).
- `infrastructure/config_loader.py`: carga de `config/config.json` y variables de entorno con `python-dotenv`.
- `services/summarizer.py`: caso de uso de ejemplo sobre `LLMClient`.
- `config/config.json`: definición de `logical_models` y `destinations`.

## Uso rápido

1. Configura las variables de entorno en `.env` (a partir de `.env.example`) con las claves y URLs de los destinos declarados en `config/config.json`.
2. Ejecuta el resumidor por consola:

```bash
python main.py --model rapido "Texto largo que quieres resumir..."