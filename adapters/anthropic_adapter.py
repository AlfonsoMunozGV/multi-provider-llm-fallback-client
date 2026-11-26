from anthropic import Anthropic, APIConnectionError, APIStatusError, APITimeoutError

from core.contracts import ProviderAdapter
from core.exceptions import NonRetryableLLMError, RetryableLLMError
from core.models import LLMResponse


class AnthropicAdapter(ProviderAdapter):

    def __init__(self, api_key: str, base_url: str):
        self.client = Anthropic(
            api_key=api_key,
            base_url=base_url,
            max_retries=0,
            timeout=30.0
        )

    def generate(
        self,
        model: str,
        prompt: str,
        destination: str
    ) -> LLMResponse:

        try:
            response = self.client.messages.create(
                model=model,
                max_tokens=1024,
                system="Resume el siguiente texto de forma clara y concisa",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            text = "".join(
                block.text
                for block in response.content
                if block.type == "text"
            )

            return LLMResponse(
                text=text,
                stop_reason=response.stop_reason,
                tokens=(
                    response.usage.input_tokens
                    + response.usage.output_tokens
                ),
                model=model,
                destination=destination
            )

        except APITimeoutError as error:
            raise RetryableLLMError(
                f"Timeout en Anthropic: {error}"
            ) from error

        except APIConnectionError as error:
            raise RetryableLLMError(
                f"Error de conexión con Anthropic: {error}"
            ) from error

        except APIStatusError as error:

            if error.status_code == 429 or error.status_code >= 500:
                raise RetryableLLMError(
                    f"Error temporal de Anthropic ({error.status_code}): {error}"
                ) from error

            raise NonRetryableLLMError(
                f"Error no recuperable de Anthropic ({error.status_code}): {error}"
            ) from error
