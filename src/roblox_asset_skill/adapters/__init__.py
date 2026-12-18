from dataclasses import dataclass
from typing import Protocol

from ..prompts import system_prompt, task_prompt
from ..task import AssetTask
from ..validate import check_program, extract_code


class Adapter(Protocol):
    def complete(self, system: str, user: str) -> str: ...


@dataclass
class Generation:
    code: str
    errors: list[str]


def get_adapter(name: str) -> Adapter:
    if name == "claude":
        from .claude import ClaudeAdapter
        return ClaudeAdapter()
    from .openai_compat import PROVIDERS, OpenAICompatAdapter
    if name in PROVIDERS:
        return OpenAICompatAdapter(PROVIDERS[name])
    raise ValueError(f"unknown agent {name!r}; choose from claude, {', '.join(PROVIDERS)}")


def generate(task: AssetTask, adapter: Adapter) -> Generation:
    reply = adapter.complete(system_prompt(), task_prompt(task))
    code = extract_code(reply)
    return Generation(code=code, errors=check_program(code))
