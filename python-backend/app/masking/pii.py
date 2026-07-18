"""Privacy masking — MUST run before any LLM / embedding call."""

from __future__ import annotations

import re
from collections.abc import Callable

Replacement = str | Callable[[re.Match[str]], str]


def _mask_account(match: re.Match[str]) -> str:
    return f"XXXXXX{match.group(0)[-4:]}"


def _mask_email_or_upi(match: re.Match[str]) -> str:
    return f"XXXX@{match.group(0).split('@', 1)[1]}"


_PATTERNS: list[tuple[str, re.Pattern[str], Replacement]] = [
    # Prefer structured IDs first; plain digit runs last as account numbers.
    ("pan", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "XXXXX0000X"),
    ("card", re.compile(r"\b(?:\d{4}[-\s]){3}\d{4}\b"), "XXXX-XXXX-XXXX-XXXX"),
    ("aadhaar", re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b"), "XXXX XXXX XXXX"),
    ("ifsc", re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"), "XXXX0000000"),
    ("phone", re.compile(r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b"), "XXXXXX0000"),
    (
        "email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        _mask_email_or_upi,
    ),
    ("upi", re.compile(r"\b[A-Za-z0-9._-]{2,}@[A-Za-z]{2,}\b"), _mask_email_or_upi),
    ("account", re.compile(r"\b\d{9,18}\b"), _mask_account),
]


def mask_sensitive_text(text: str) -> str:
    if not text:
        return text

    masked = text
    for _name, pattern, replacement in _PATTERNS:
        masked = pattern.sub(replacement, masked)
    return masked
