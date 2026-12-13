#!/usr/bin/env python3
"""
gemini_keys.py — Shared API key loader and automatic failover helper for Google AI Studio.

Loads GEMINI_API_KEY plus any numbered keys (GEMINI_API_KEY_1, GEMINI_API_KEY_2, ...)
from the workspace .env file and process environment, and automatically falls back
to the next key when a key returns 429 (quota/rate limit) or 503 (service unavailable).
"""
import os
import re
from pathlib import Path
from typing import Callable, TypeVar

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
T = TypeVar("T")


def load_gemini_keys() -> list[tuple[str, str]]:
    """Return ordered, deduplicated list of (key_name, api_key) tuples."""
    env_path = ROOT / ".env"
    merged: dict[str, str] = {}
    if env_path.exists():
        for k, v in dotenv_values(env_path).items():
            if v:
                merged[k] = v.strip().strip('"').strip("'")
    for k, v in os.environ.items():
        if v and (k == "GEMINI_API_KEY" or re.fullmatch(r"GEMINI_API_KEY_\d+", k)):
            merged[k] = v.strip().strip('"').strip("'")

    numbered = sorted(
        (k for k in merged if re.fullmatch(r"GEMINI_API_KEY_\d+", k)),
        key=lambda name: int(name.rsplit("_", 1)[1]),
    )
    ordered_names = (["GEMINI_API_KEY"] if "GEMINI_API_KEY" in merged else []) + numbered

    seen: set[str] = set()
    result: list[tuple[str, str]] = []
    for name in ordered_names:
        val = merged[name]
        if val and val not in seen:
            seen.add(val)
            result.append((name, val))
    return result


def is_retryable_quota_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        token in msg
        for token in (
            "429", "too_many_requests", "rate limit", "quota", "resource_exhausted",
            "503", "403", "free tier is not available", "permission_denied",
        )
    )


def call_with_key_fallback(
    fn: Callable[[str, str], T],
    preferred_key_name: str | None = None,
) -> tuple[T, str]:
    """
    Execute fn(key_name, api_key) across all configured Gemini API keys until one succeeds.
    Returns (result, winning_key_name).
    """
    keys = load_gemini_keys()
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY or GEMINI_API_KEY_N found in .env or environment.")

    if preferred_key_name:
        keys = sorted(keys, key=lambda pair: 0 if pair[0] == preferred_key_name else 1)

    last_err: Exception | None = None
    for idx, (name, api_key) in enumerate(keys):
        try:
            return fn(name, api_key), name
        except Exception as exc:
            last_err = exc
            if is_retryable_quota_error(exc) and idx < len(keys) - 1:
                print(f"  [fallback] {name} hit quota/rate limit -> trying {keys[idx + 1][0]}...", flush=True)
                continue
            raise

    assert last_err is not None
    raise last_err
