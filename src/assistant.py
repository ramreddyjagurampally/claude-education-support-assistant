from __future__ import annotations

import os
from dataclasses import dataclass
from time import perf_counter

from anthropic import Anthropic

from .document_store import SourceChunk
from .prompts import MODE_INSTRUCTIONS, SYSTEM_PROMPT


@dataclass(frozen=True)
class AssistantResponse:
    text: str
    model: str
    latency_seconds: float
    input_tokens: int | None
    output_tokens: int | None


def ask_claude(query: str, chunks: list[SourceChunk], mode: str, model: str | None = None) -> AssistantResponse:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured.")

    selected_model = model or os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")
    client = Anthropic(api_key=api_key)

    sources = "\n\n".join(
        f'<source id="{item.source_id}" filename="{item.filename}">\n{item.text}\n</source>'
        for item in chunks
    ) or "[No relevant source passages were retrieved.]"

    prompt = f"""
MODE:
{MODE_INSTRUCTIONS.get(mode, MODE_INSTRUCTIONS["Student support"])}

SOURCE PASSAGES:
{sources}

USER QUESTION:
{query}

Return only the answer for the end user.
""".strip()

    started = perf_counter()
    message = client.messages.create(
        model=selected_model,
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    latency = perf_counter() - started

    text = "\n".join(
        block.text for block in message.content if getattr(block, "type", None) == "text"
    ).strip()
    usage = getattr(message, "usage", None)

    return AssistantResponse(
        text=text,
        model=selected_model,
        latency_seconds=latency,
        input_tokens=getattr(usage, "input_tokens", None),
        output_tokens=getattr(usage, "output_tokens", None),
    )
