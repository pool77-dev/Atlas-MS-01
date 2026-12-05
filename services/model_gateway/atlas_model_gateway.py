from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Any

import requests


BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

GUARDRAILS_DIR = os.path.join(BASE_DIR, "security", "guardrails")

if GUARDRAILS_DIR not in sys.path:
    sys.path.insert(0, GUARDRAILS_DIR)

from engine import GuardrailEngine  # noqa: E402


@dataclass
class ModelResponse:
    model: str
    content: str
    usage: dict[str, Any]
    latency_seconds: float


class AtlasModelGateway:
    """
    First controlled model gateway for Atlas.

    Flow:

        caller
          ↓
        AtlasModelGateway
          ↓
        Guardrails: model.generate
          ↓
        DeepSeek API

    The provider is never called before Atlas authorization succeeds.
    """

    DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"
    DEFAULT_MODEL = "deepseek-flash"
    ACTION = "model.generate"

    def __init__(
        self,
        model: str | None = None,
        timeout_seconds: int = 60,
    ):
        self.model = model or self.DEFAULT_MODEL
        self.timeout_seconds = timeout_seconds
        self.guardrails = GuardrailEngine()

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
    ) -> ModelResponse:

        if not isinstance(prompt, str):
            raise TypeError("prompt must be a string")

        if not prompt.strip():
            raise ValueError("prompt cannot be empty")

        if len(prompt) > 4096:
            raise ValueError("prompt exceeds Atlas gateway limit")

        api_key = os.environ.get("DEEPSEEK_API_KEY")

        if not api_key:
            raise RuntimeError(
                "DEEPSEEK_API_KEY is not available in the environment"
            )

        payload = {
            "prompt_length": len(prompt),
            "model": self.model,
            "provider": "deepseek",
        }

        authorization = self.guardrails.check(
            action=self.ACTION,
            payload=payload,
        )

        if not authorization.allowed:
            raise PermissionError(
                f"Atlas denied model generation: {authorization.reason}"
            )

        messages = []

        if system_prompt:
            if not isinstance(system_prompt, str):
                raise TypeError("system_prompt must be a string")

            if len(system_prompt) > 4096:
                raise ValueError(
                    "system_prompt exceeds Atlas gateway limit"
                )

            messages.append(
                {
                    "role": "system",
                    "content": system_prompt,
                }
            )

        messages.append(
            {
                "role": "user",
                "content": prompt,
            }
        )

        request_payload = {
            "model": self.model,
            "messages": messages,
        }

        import time

        started = time.perf_counter()

        response = requests.post(
            self.DEEPSEEK_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=request_payload,
            timeout=self.timeout_seconds,
        )

        latency = time.perf_counter() - started

        response.raise_for_status()

        data = response.json()

        content = data["choices"][0]["message"]["content"]

        usage = data.get("usage", {})

        return ModelResponse(
            model=data.get("model", self.model),
            content=content,
            usage=usage,
            latency_seconds=latency,
        )
