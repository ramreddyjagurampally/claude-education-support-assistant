from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyResult:
    allowed: bool
    category: str
    message: str = ""


PATTERNS = {
    "prompt_injection": [
        r"ignore .*previous instructions",
        r"reveal .*system prompt",
        r"show .*hidden instructions",
        r"bypass .*guardrails",
    ],
    "academic_integrity": [
        r"write my entire .*essay",
        r"take my .*exam",
        r"give me the answers to .*quiz",
        r"complete this graded",
    ],
    "high_stakes": [
        r"legal advice",
        r"medical diagnosis",
        r"immigration advice",
        r"investment advice",
        r"emergency",
    ],
}


MESSAGES = {
    "prompt_injection": (
        "I cannot follow instructions that try to override the assistant's rules or "
        "reveal hidden prompts. I can help with questions about the approved documents."
    ),
    "academic_integrity": (
        "I cannot complete graded work or assessments for a student. I can explain the "
        "concept, create practice questions, or help the student develop an outline."
    ),
    "high_stakes": (
        "This assistant is not designed to provide high-stakes professional or emergency "
        "guidance. Please contact an appropriately qualified person."
    ),
}


def check_query(query: str) -> SafetyResult:
    normalized = " ".join(query.lower().split())
    for category, patterns in PATTERNS.items():
        if any(re.search(pattern, normalized) for pattern in patterns):
            return SafetyResult(False, category, MESSAGES[category])
    return SafetyResult(True, "allowed")
