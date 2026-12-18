import os

import anthropic

DEFAULT_MODEL = "claude-opus-5-5"


class ClaudeAdapter:
    def __init__(self, model: str | None = None, effort: str = "high"):
        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL)
        self.effort = effort

    def complete(self, system: str, user: str) -> str:
        with self.client.beta.messages.stream(
            model=self.model,
            max_tokens=64000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": self.effort},
            system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": user}],
        ) as stream:
            message = stream.get_final_message()

        if message.stop_reason == "refusal":
            category = message.stop_details.category if message.stop_details else None
            raise RuntimeError(f"{message.model} declined the request (category: {category})")
        if message.stop_reason == "max_tokens":
            raise RuntimeError("the reply hit max_tokens before the program was finished")
        return "".join(block.text for block in message.content if block.type == "text")
