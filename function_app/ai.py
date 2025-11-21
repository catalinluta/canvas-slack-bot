import json
import logging
from typing import Dict, List

from openai import AzureOpenAI

from .config import Config


class AIClient:
    def __init__(self, config: Config):
        self.logger = logging.getLogger(__name__)
        self.client = AzureOpenAI(
            api_key=config.azure_openai_key,
            api_version=config.azure_openai_api_version,
            azure_endpoint=config.azure_openai_endpoint,
        )
        self.deployment_name = config.azure_deployment_name

    def run(self, canvas_markdown: str, user_message: str) -> Dict[str, str]:
        messages = build_prompt_messages(canvas_markdown, user_message)
        try:
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                response_format={"type": "json_object"},
                messages=messages,
            )
        except Exception:
            self.logger.exception("Azure OpenAI request failed")
            raise

        content = response.choices[0].message.content if response.choices else ""
        return parse_model_response(content)


def build_prompt_messages(canvas_markdown: str, user_message: str) -> List[Dict[str, str]]:
    system_prompt = (
        "You are Alfred. You manage a Slack Canvas task board in Markdown. "
        'Return a JSON object with fields: "action" ("reply" or "update"), '
        '"message" (string for the user), and "canvas_markdown" (new Markdown when action is update). '
        "Prefer concise output. Only return JSON."
    )
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Current Canvas:\n{canvas_markdown}\n\nUser Request:\n{user_message}"},
    ]


def parse_model_response(content: str) -> Dict[str, str]:
    if not content:
        return {"action": "reply", "message": "I was unable to generate a response.", "canvas_markdown": ""}
    try:
        parsed = json.loads(content)
        action = parsed.get("action")
        if action not in {"reply", "update"}:
            action = "reply"
        return {
            "action": action,
            "message": parsed.get("message", ""),
            "canvas_markdown": parsed.get("canvas_markdown", ""),
        }
    except json.JSONDecodeError:
        return {"action": "reply", "message": content, "canvas_markdown": ""}
