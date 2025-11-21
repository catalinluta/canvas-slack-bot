import json
import os
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class Config:
    slack_bot_token: str
    slack_signing_secret: str
    azure_openai_endpoint: str
    azure_openai_key: str
    azure_deployment_name: str
    target_canvas_id: Optional[str] = None
    channel_canvas_map: Optional[Dict[str, str]] = None
    azure_openai_api_version: str = "2024-02-15-preview"


class ConfigError(Exception):
    pass


def _load_channel_map(raw: Optional[str]) -> Optional[Dict[str, str]]:
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError("CHANNEL_CANVAS_MAP must be a JSON object")
        return {str(k): str(v) for k, v in parsed.items()}
    except json.JSONDecodeError as exc:
        raise ConfigError("Invalid CHANNEL_CANVAS_MAP JSON") from exc


def load_config() -> Config:
    required = {
        "SLACK_BOT_TOKEN": os.getenv("SLACK_BOT_TOKEN"),
        "SLACK_SIGNING_SECRET": os.getenv("SLACK_SIGNING_SECRET"),
        "AZURE_OPENAI_ENDPOINT": os.getenv("AZURE_OPENAI_ENDPOINT"),
        "AZURE_OPENAI_KEY": os.getenv("AZURE_OPENAI_KEY"),
        "AZURE_DEPLOYMENT_NAME": os.getenv("AZURE_DEPLOYMENT_NAME"),
    }

    missing = [k for k, v in required.items() if not v]
    if missing:
        raise ConfigError(f"Missing required environment variables: {', '.join(missing)}")

    channel_map = _load_channel_map(os.getenv("CHANNEL_CANVAS_MAP"))

    return Config(
        slack_bot_token=required["SLACK_BOT_TOKEN"],
        slack_signing_secret=required["SLACK_SIGNING_SECRET"],
        azure_openai_endpoint=required["AZURE_OPENAI_ENDPOINT"],
        azure_openai_key=required["AZURE_OPENAI_KEY"],
        azure_deployment_name=required["AZURE_DEPLOYMENT_NAME"],
        target_canvas_id=os.getenv("TARGET_CANVAS_ID"),
        channel_canvas_map=channel_map,
        azure_openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
    )
