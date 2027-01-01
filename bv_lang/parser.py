"""
bv_dsl.py — BlockVista Strategy Language (.bv) v0.3 Parser & Safety Validator.
Open-source (Apache-2.0) multi-asset declarative trading DSL built for humans and AI agents.
Supports Equities, F&O, Crypto, Forex, and Commodities with Rattle-inspired formal contracts
and Blood-inspired explicit capability leashes (capabilities:).
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

SUPPORTED_ASSET_CLASSES = {
    "EQUITY",
    "OPTIONS",
    "FUTURES",
    "CRYPTO",
    "FOREX",
    "COMMODITY",
}
ALLOWED_CAPABILITIES = {
    "read_quotes",
    "read_candles",
    "read_depth",
    "read_positions",
    "place_order",
    "place_mis_order",
    "modify_sl",
    "send_alert",
}
FORBIDDEN_CAPABILITIES = {"sell_cnc", "network_other", "shell_exec", "fs_write"}


@dataclass
class StrategySpec:
    name: str
    asset_class: str = "EQUITY"
    market: str = "NSE_EQ"
    product: str = "MIS"
    capabilities: list[str] = field(default_factory=list)
    guards: list[str] = field(default_factory=list)
    entry: str = ""
    exit_rules: list[str] = field(default_factory=list)
    never: list[str] = field(default_factory=list)


class DSLValidationError(ValueError):
    """Raised when a .bv strategy violates grammar or hard risk invariants."""


def parse_bv(source: str) -> StrategySpec:
    """Parse a declarative .bv strategy block into a validated StrategySpec."""
    m = re.search(r'strategy\s+"([^"]+)"\s*\{(.*)\}', source, flags=re.DOTALL)
    if not m:
        raise DSLValidationError('Expected: strategy "<name>" { ... }')
    spec = StrategySpec(name=m.group(1).strip())
    body = m.group(2)

    for raw in body.splitlines():
        line = raw.strip().split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = line.split(":", 1)
        k = key.strip().lower()
        v = val.strip()
        if k == "asset_class":
            spec.asset_class = v.upper()
        elif k == "market":
            spec.market = v.split(",")[0].strip().upper()
            if "product:" in v:
                spec.product = v.split("product:", 1)[1].strip().upper()
        elif k == "product":
            spec.product = v.upper()
        elif k == "capabilities":
            spec.capabilities = [x.strip().lower() for x in v.split(",") if x.strip()]
        elif k == "guard":
            spec.guards = [x.strip() for x in v.split(",") if x.strip()]
        elif k == "entry":
            spec.entry = v
        elif k == "exit":
            spec.exit_rules = [x.strip() for x in v.split(",") if x.strip()]
        elif k == "never":
            spec.never = [x.strip() for x in v.split(",") if x.strip()]

    validate_bv(spec)
    return spec


def validate_bv(spec: StrategySpec) -> None:
    """Hard formal safety contracts (inspired by Rattle requires/ensures)."""
    if spec.asset_class not in SUPPORTED_ASSET_CLASSES:
        raise DSLValidationError(
            f"Unsupported asset_class '{spec.asset_class}'. Use one of: {sorted(SUPPORTED_ASSET_CLASSES)}"
        )
    if not spec.entry:
        raise DSLValidationError("Missing required 'entry:' condition.")
    exit_joined = " ".join(spec.exit_rules).lower()
    if "sl" not in exit_joined:
        raise DSLValidationError("Safety contract violation: 'exit:' must define a stop-loss (sl).")
    if "tp" not in exit_joined and "target" not in exit_joined:
        raise DSLValidationError("Safety contract violation: 'exit:' must define a target (tp).")
    if spec.product == "CNC" and "sell" in spec.entry.lower():
        raise DSLValidationError("Safety contract violation: automated CNC sells are forbidden.")
    for cap in spec.capabilities:
        if cap in FORBIDDEN_CAPABILITIES:
            raise DSLValidationError(f"Capability violation: '{cap}' is strictly forbidden.")
        if cap not in ALLOWED_CAPABILITIES:
            raise DSLValidationError(f"Capability violation: unknown capability '{cap}'.")


def compile_to_json(source: str) -> str:
    return json.dumps(asdict(parse_bv(source)), indent=2)


if __name__ == "__main__":
    sample = Path(__file__).parent / "examples" / "vwap_pullback.bv"
    if sample.exists():
        print(compile_to_json(sample.read_text(encoding="utf-8")))
