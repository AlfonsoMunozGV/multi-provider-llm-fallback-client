import json
from pathlib import Path

from dotenv import load_dotenv


class ConfigLoader:

    def __init__(self, config_path: str):
        load_dotenv()

        self.config_path = Path(config_path)

    def load(self) -> dict:

        with self.config_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            config = json.load(file)

        return config