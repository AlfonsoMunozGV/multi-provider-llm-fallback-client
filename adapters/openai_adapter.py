from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI

from core.contracts import ProviderAdapter
from core.exceptions import NonRetryableLLMError, RetryableLLMError
from core.models import LLMResponse


class OpenAIAdapter(ProviderAdapter):

    def __init__(self, api_key: str, base_url: str):
        self.client = OpenAI(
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
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "Resume el siguiente texto de forma clara y concisa"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            return LLMResponse(
                text=response.choices[0].message.content or "",
                stop_reason=response.choices[0].finish_reason,
                tokens=response.usage.total_tokens,
                model=model,
                destination=destination
            )

        except APITimeoutError as error:
            raise RetryableLLMError(
                f"Timeout en OpenAI: {error}"
            ) from error

        except APIConnectionError as error:
            raise RetryableLLMError(
                f"Error de conexión con OpenAI: {error}"
            ) from error

        except APIStatusError as error:

            if error.status_code == 429 or error.status_code >= 500:
                raise RetryableLLMError(  
                    f"Error temporal de OpenAI ({error.status_code}): {error}"
                ) from error

            raise NonRetryableLLMError(
                f"Error no recuperable de OpenAI ({error.status_code}): {error}"
            ) from error