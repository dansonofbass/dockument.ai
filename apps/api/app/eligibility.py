"""Versioned official free availability, separate from unobservable account billing."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .registry import ROOT

LOCATION = ROOT / "packages/contracts/free-tier-models.json"
if not LOCATION.exists():
    LOCATION = Path(__file__).parent / "assets/free-tier-models.json"


def registry():
    return json.loads(LOCATION.read_text(encoding="utf-8"))


def metadata(provider: str, model: dict, approved=()):
    result = dict(model)
    catalog = registry()
    review = next(
        (r for r in catalog["models"] if r["provider"] == provider and r["model"] == model["id"]), None
    )
    review = review or {}
    current = (
        bool(review)
        and 0
        <= (date.today() - date.fromisoformat(review["verified_on"])).days
        <= catalog["review_after_days"]
    )
    known_paid = bool(current and review["availability"] == "paid")
    zero = model.get("free_status") == "advertised_zero_cost"
    pricing = model.get("pricing") or {}
    if provider == "openrouter":
        try:
            known_paid |= any(
                Decimal(str(pricing[k])) > 0 for k in ("prompt", "completion", "request") if k in pricing
            )
        except (InvalidOperation, ValueError):
            zero = False
    official = bool(current and review["availability"] == "documented_free_tier")
    reviewed = provider + ":" + model["id"] in approved
    modalities = review["modalities"] if current else model.get("modalities")
    incompatible = any(
        term in model["id"].lower()
        for term in (
            "tts",
            "orpheus",
            "whisper",
            "transcribe",
            "lyria",
            "nano-banana",
            "image",
            "guard",
            "robotics",
            "live",
            "antigravity",
            "computer-use",
            "deep-research",
        )
    )
    compatible = not incompatible and bool(modalities and "text" in modalities)
    eligible = compatible and not known_paid and (official or zero or reviewed)
    reason = (
        "paid_model_blocked"
        if known_paid
        else "model_not_contract_compatible"
        if not compatible
        else None
        if eligible
        else "model_pricing_unknown"
    )
    result.update(
        {
            "officially_free": official or zero,
            "administrator_reviewed": reviewed,
            "eligibility": "paid"
            if known_paid
            else "documented_free_tier"
            if official
            else "advertised_zero_cost"
            if zero
            else "administrator_reviewed"
            if reviewed
            else "unknown_pricing",
            "eligible": eligible,
            "contract_compatible": compatible,
            "eligibility_reason": reason,
            "eligibility_label": {
                "paid_model_blocked": "Paid model: blocked by free-only policy",
                "model_not_contract_compatible": "Not a text contract extraction model",
                "model_pricing_unknown": "Free availability unverified: select a documented free model or ask the owner to review this exact ID",
            }.get(
                reason or "",
                "Zero-cost catalog model" if zero else "Free-tier model: confirm your account eligibility",
            ),
            "account_eligibility": "not_verified; explicit caller acknowledgement required",
            "pricing_url": review["source_url"]
            if current
            else {
                "gemini": "https://ai.google.dev/gemini-api/docs/pricing",
                "groq": "https://console.groq.com/docs/rate-limits",
                "openrouter": "https://openrouter.ai/models?pricing=free",
            }[provider],
            "verified_on": review["verified_on"] if current else None,
            "registry_version": catalog["version"],
            "rate_limits": review.get("rate_limits") if current else None,
            "modalities": modalities or [],
        }
    )
    if current:
        result["structured_output"] = review["structured_output"]
    return result


def public_approvals():
    # Nonsecret exact-model approvals are shared, never an administrator credential/catalog.
    # A missing/unmigrated DB cannot disable built-in documented free models.
    from sqlalchemy.exc import SQLAlchemyError

    from .admin_settings import get_settings

    try:
        return get_settings()["approved_free_models"]
    except SQLAlchemyError:
        return []
