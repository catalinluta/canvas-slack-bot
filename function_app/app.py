import logging
from typing import Any, Dict

from slack_bolt import App
from slack_bolt.adapter.azure_functions import SlackRequestHandler

from .ai import AIClient
from .canvas_client import CanvasClient, CanvasError
from .config import Config, ConfigError, load_config

logger = logging.getLogger(__name__)

try:
    config: Config = load_config()
    app = App(token=config.slack_bot_token, signing_secret=config.slack_signing_secret)
    ai_client = AIClient(config)
    canvas_client = CanvasClient(app.client, config)
except ConfigError as exc:
    logger.error("Configuration error during startup: %s", exc)
    raise


@app.event("app_mention")
def handle_app_mention(event: Dict[str, Any], say):
    channel_id = event.get("channel")
    user_message = event.get("text", "")
    thread_ts = event.get("ts")

    try:
        canvas_id = canvas_client.resolve_canvas_id(channel_id)
        canvas_markdown = canvas_client.read_canvas(canvas_id)
    except CanvasError as exc:
        logger.exception("Canvas error")
        say(text="I could not access the canvas configuration. Please check TARGET_CANVAS_ID or channel mapping.", thread_ts=thread_ts)
        return

    try:
        ai_result = ai_client.run(canvas_markdown, user_message)
    except Exception:
        say(text="I could not reach the AI service. Please try again later.", thread_ts=thread_ts)
        return

    action = ai_result.get("action")
    message = ai_result.get("message", "Done.")

    if action == "update":
        new_markdown = ai_result.get("canvas_markdown", "")
        if not new_markdown:
            say(text="AI did not provide updated canvas content.", thread_ts=thread_ts)
            return
        try:
            canvas_client.update_canvas(canvas_id, new_markdown)
            say(text=message or "Updated the canvas.", thread_ts=thread_ts)
        except CanvasError:
            say(text="Failed to update the canvas. Please try again.", thread_ts=thread_ts)
    else:
        say(text=message or "Here you go.", thread_ts=thread_ts)


handler = SlackRequestHandler(app)
