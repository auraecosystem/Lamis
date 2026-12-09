"""Strict, fail-closed parsing for vision-driven robot action decisions.

This module deliberately has no hardware or vendor SDK dependencies so its
policy can be unit-tested on ordinary CI runners.
"""
from dataclasses import dataclass
import json
import math
from typing import Collection


@dataclass(frozen=True)
class ActionDecision:
    action: str
    confidence: float
    reason: str


def parse_action_decision(
    raw: str,
    allowed_actions: Collection[str],
    minimum_confidence: float = 0.95,
) -> ActionDecision:
    """Parse one strict JSON decision; reject prose, ambiguity, and weak scores."""
    if isinstance(minimum_confidence, bool) or not isinstance(minimum_confidence, (int, float)) or not math.isfinite(float(minimum_confidence)) or not 0.0 <= float(minimum_confidence) <= 1.0:
        raise ValueError("minimum_confidence must be finite and between 0 and 1")
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("empty action decision")
    try:
        payload = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("decision must be a single JSON object") from exc

    if not isinstance(payload, dict):
        raise ValueError("decision must be a JSON object")
    if set(payload) != {"action", "confidence", "reason"}:
        raise ValueError("decision must contain exactly action, confidence, and reason")

    action = payload["action"]
    confidence = payload["confidence"]
    reason = payload["reason"]

    if not isinstance(action, str):
        raise ValueError("action must be a string")
    action = action.strip().lower()
    normalized_allowed = {item.strip().lower() for item in allowed_actions}
    normalized_allowed.add("no_action")
    if action not in normalized_allowed:
        raise ValueError("action is not in the allowlist")

    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ValueError("confidence must be a number between 0 and 1")
    confidence = float(confidence)
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1")
    if action != "no_action" and confidence < minimum_confidence:
        raise ValueError("confidence is below the configured action threshold")

    if (not isinstance(reason, str) or not reason.strip() or len(reason) > 300
            or any(ord(char) < 32 or ord(char) == 127 for char in reason)):
        raise ValueError("reason must be printable text of at most 300 characters")

    return ActionDecision(action=action, confidence=confidence, reason=reason.strip())


def action_is_enabled(enabled: bool, approved: bool) -> bool:
    """Require both deployment opt-in and per-action operator approval."""
    return enabled is True and approved is True
