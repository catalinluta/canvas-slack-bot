# canvas-slack-bot

Alfred: Slack Canvas task manager running on Azure Functions + Azure OpenAI.

## Quick start
1) Copy `local.settings.json.example` to `local.settings.json` and fill env vars (Slack tokens, Azure OpenAI, canvas IDs).
2) Install deps: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.
3) Run the function locally: `func start`.
4) Point Slack Event Subscriptions to the Function URL. Alfred listens for `app_mention`.

## Project layout
- `function_app/__init__.py` – Azure Function entrypoint.
- `function_app/app.py` – Slack Bolt app and `app_mention` handler.
- `function_app/canvas_client.py` – Canvas read/write helpers.
- `function_app/ai.py` – Azure OpenAI client and prompt handling.
- `function_app/config.py` – Environment config loader.

## Notes
- Required scopes: `app_mentions:read`, `chat:write`, `canvases:read`, `canvases:write`.
- `TARGET_CANVAS_ID` is used unless `CHANNEL_CANVAS_MAP` provides a per-channel canvas mapping.
