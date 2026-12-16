"""Fetches live per-token pricing for a model from OpenRouter's public /models endpoint
(no API key required, not a billed inference call)."""
from __future__ import annotations

import httpx

from .cost_guard import ModelPricing

OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"

# Known model aliases / canonical OpenRouter slugs
MODEL_ALIASES = {
    "z-ai/glm-5.3-flash:free": "z-ai/glm-5.3-flash",
}


def resolve_model_id(model_id: str) -> str:
    """Normalize model identifier to canonical OpenRouter model slug."""
    if model_id in MODEL_ALIASES:
        return MODEL_ALIASES[model_id]
    return model_id


def fetch_pricing(model_id: str) -> ModelPricing:
    target_id = resolve_model_id(model_id)
    response = httpx.get(OPENROUTER_MODELS_URL, timeout=30.0)
    response.raise_for_status()
    entries = response.json()["data"]

    # First attempt: exact match with target_id
    for entry in entries:
        if entry["id"] == target_id:
            pricing = entry["pricing"]
            return ModelPricing(
                prompt_usd_per_token=float(pricing["prompt"]),
                completion_usd_per_token=float(pricing["completion"]),
            )

    # Second attempt: if model had :free suffix, attempt stripped slug
    if target_id.endswith(":free"):
        base_id = target_id[:-5]
        for entry in entries:
            if entry["id"] == base_id:
                pricing = entry["pricing"]
                return ModelPricing(
                    prompt_usd_per_token=float(pricing["prompt"]),
                    completion_usd_per_token=float(pricing["completion"]),
                )

    raise ValueError(f"model {model_id!r} (resolved: {target_id!r}) not found in OpenRouter /models listing")
