import argparse
from pathlib import Path

from core.client import ConfigurableLLMClient
from core.exceptions import LLMError
from core.router import Router
from infrastructure.config_loader import ConfigLoader
from services.summarizer import Summarizer


def build_summarizer() -> Summarizer:
    """Composition Root: construye y conecta las dependencias de la aplicación."""
    project_dir = Path(__file__).resolve().parent
    config_path = project_dir / "config" / "config.json"

    config = ConfigLoader(str(config_path)).load()
    router = Router(config)
    client = ConfigurableLLMClient(router)
    return Summarizer(client)


def main():
    parser = argparse.ArgumentParser(
        description="Resume un texto utilizando un modelo lógico configurable."
    )
    parser.add_argument(
        "--model",
        default="rapido",
        help="Modelo lógico definido en config.json (por defecto: rapido).",
    )
    parser.add_argument(
        "text",
        nargs="*",
        help="Texto que se desea resumir. Si se omite, se solicitará por consola.",
    )
    args = parser.parse_args()

    text_to_summarize = " ".join(args.text).strip()
    if not text_to_summarize:
        text_to_summarize = input("Introduce el texto que quieres resumir:\n").strip()

    if not text_to_summarize:
        parser.error("Debes proporcionar un texto para resumir.")

    try:
        summarizer = build_summarizer()
        response = summarizer.summarize(
            text=text_to_summarize,
            model=args.model,
        )
    except LLMError as error:
        parser.exit(status=1, message=f"\nError del cliente LLM: {error}\n")

    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    print(response.text)
    print("\n" + "-" * 60)
    print(f"Modelo lógico solicitado: {args.model}")
    print(f"Modelo real utilizado:    {response.model}")
    print(f"Destino que respondió:    {response.destination}")
    print(f"Motivo de parada:         {response.stop_reason}")
    print(f"Tokens totales:           {response.tokens}")
    print("=" * 60)


if __name__ == "__main__":
    main()