import os
from dataclasses import dataclass

from openai import OpenAI


@dataclass(frozen=True)
class Provider:
    key_env: str
    model_env: str
    base_url: str | None = None
    base_url_env: str | None = None


PROVIDERS = {
    "openai": Provider(key_env="OPENAI_API_KEY", model_env="OPENAI_MODEL"),
    "xai": Provider(key_env="XAI_API_KEY", model_env="XAI_MODEL", base_url="https://api.x.ai/v1"),
    "generic": Provider(key_env="LLM_API_KEY", model_env="LLM_MODEL", base_url_env="LLM_BASE_URL"),
}


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"set {name} to use this agent")
    return value


class OpenAICompatAdapter:
    def __init__(self, provider: Provider):
        base_url = provider.base_url
        if provider.base_url_env:
            base_url = _require_env(provider.base_url_env)
        self.client = OpenAI(api_key=_require_env(provider.key_env), base_url=base_url)
        self.model = _require_env(provider.model_env)

    def complete(self, system: str, user: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        choice = response.choices[0]
        if choice.finish_reason == "length":
            raise RuntimeError("the reply hit the length limit before the program was finished")
        return choice.message.content or ""
