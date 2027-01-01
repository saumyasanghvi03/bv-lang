"""JSON Schema export for LLM structured outputs (OpenAI/Anthropic/Gemini/Groq compatible)."""
from __future__ import annotations

import json
from .parser import ALLOWED_CAPABILITIES, SUPPORTED_ASSET_CLASSES


def get_strategy_json_schema() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "bv-lang StrategySpec",
        "description": "Safety-verified multi-asset trading strategy specification for AI agents.",
        "type": "object",
        "required": ["name", "asset_class", "market", "product", "capabilities", "entry", "exit_rules"],
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string", "minLength": 1},
            "asset_class": {"type": "string", "enum": sorted(SUPPORTED_ASSET_CLASSES)},
            "market": {"type": "string", "minLength": 1},
            "product": {"type": "string", "minLength": 1},
            "capabilities": {
                "type": "array",
                "items": {"type": "string", "enum": sorted(ALLOWED_CAPABILITIES)},
            },
            "guards": {"type": "array", "items": {"type": "string"}},
            "entry": {"type": "string", "minLength": 1},
            "exit_rules": {
                "type": "array",
                "minItems": 2,
                "items": {"type": "string"},
                "description": "Must include both a hard stop-loss (sl) and target (tp).",
            },
            "never": {"type": "array", "items": {"type": "string"}},
        },
    }


if __name__ == "__main__":
    print(json.dumps(get_strategy_json_schema(), indent=2))
