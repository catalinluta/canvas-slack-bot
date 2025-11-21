import logging
from typing import Optional

from slack_sdk import WebClient

from .config import Config


class CanvasError(Exception):
    pass


class CanvasClient:
    def __init__(self, slack_client: WebClient, config: Config):
        self.client = slack_client
        self.config = config
        self.logger = logging.getLogger(__name__)

    def resolve_canvas_id(self, channel_id: Optional[str]) -> str:
        if self.config.channel_canvas_map and channel_id:
            mapped = self.config.channel_canvas_map.get(channel_id)
            if mapped:
                return mapped
        if self.config.target_canvas_id:
            return self.config.target_canvas_id
        raise CanvasError("No canvas configured for this channel and TARGET_CANVAS_ID is not set.")

    def read_canvas(self, canvas_id: str) -> str:
        try:
            response = self.client.api_call("canvases.access", http_verb="POST", json={"canvas_id": canvas_id})
            if not response.get("ok"):
                raise CanvasError(f"Failed to read canvas {canvas_id}: {response}")
            # Slack Canvas API returns markdown content; fallback to empty string
            return response.get("canvas", {}).get("markdown", "")
        except Exception as exc:  # Slack SDK may raise SlackApiError or other errors
            raise CanvasError(f"Error reading canvas {canvas_id}") from exc

    def update_canvas(self, canvas_id: str, markdown: str) -> None:
        try:
            response = self.client.api_call(
                "canvases.edit",
                http_verb="POST",
                json={"canvas_id": canvas_id, "markdown": markdown},
            )
            if not response.get("ok"):
                raise CanvasError(f"Failed to update canvas {canvas_id}: {response}")
        except Exception as exc:
            raise CanvasError(f"Error updating canvas {canvas_id}") from exc
