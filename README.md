# bv-lang

![CI](https://github.com/saumyasanghvi03/bv-lang/actions/workflows/ci.yml/badge.svg)
![PyPI](https://img.shields.io/pypi/v/bv-lang.svg)
![Tests](https://img.shields.io/badge/pytest-13%2F13%20passing-brightgreen.svg)
![Stars](https://img.shields.io/github/stars/saumyasanghvi03/bv-lang?style=social)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-green.svg)
![Zero Telemetry](https://img.shields.io/badge/telemetry-zero-brightgreen.svg)
![Multi-Asset](https://img.shields.io/badge/assets-6%20classes-purple.svg)
![Capabilities](https://img.shields.io/badge/capabilities-allowlisted-0ea5e9.svg)
![CNC Protection](https://img.shields.io/badge/sell__cnc-hard--blocked-ef4444.svg)
![Hard SL](https://img.shields.io/badge/stop--loss-mandatory-10b981.svg)
![JSON Schema](https://img.shields.io/badge/LLM%20schema-draft%202020--12-6366f1.svg)
[![Live Playground](https://img.shields.io/badge/🤗%20Hugging%20Face-Live%20Playground-yellow.svg)](https://huggingface.co/spaces/ssanghvi03/bv-lang-playground)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-pink.svg)](https://github.com/sponsors/saumyasanghvi03)

> ⭐ **If `bv-lang` helps your project, please star the repo!** Redistributing or building on `bv-lang` requires keeping the Apache-2.0 `LICENSE` and crediting **Saumya Sanghvi** (`linkedin.com/in/ssanghvi03`).

**🚀 Try it live in your browser (zero install):** [Hugging Face Spaces Playground](https://huggingface.co/spaces/ssanghvi03/bv-lang-playground)

![bv-lang AI Agent Safety Demo](docs/demo.gif)

**A declarative, capability-based, safety-verified multi-asset Trading DSL (`.bv`) built for human traders and AI agents.**

LLMs can write trading code fast — and hallucinate away your stop-loss, accidentally sell delivery holdings, or leak unintended side effects. **`bv-lang`** fixes that at the grammar layer: **AI agents draft `.bv` specs, never raw broker order-placement code.**

---

## Who Is `bv-lang` For?

| Audience | How It Helps |
| :--- | :--- |
| **AI Agent Builders** | Give LLMs a tiny, strict target language that blocks dangerous actions before compilation. |
| **Algo & Prop Traders** | One readable, auditable source of truth across Equities, Options, Futures, Crypto, Forex & Commodities. |
| **Quant Teams & Risk Officers** | Enforce mandatory stop-loss, target, and capability limits as hard parse-time contracts. |
| **Broker / Fintech Developers** | Build clean adapters on top of validated JSON specs instead of parsing free-form prompts. |

---

## Valid Strategy (`examples/vwap_pullback.bv`)

```text
strategy "VWAP Pullback 1:2.8" {
  asset_class: EQUITY
  market: NSE_EQ, product: MIS
  capabilities: read_quotes, read_candles, place_mis_order, modify_sl, send_alert
  guard:  time >= 09:25 IST, rvol >= 1.2, max_positions = 3
  entry:  close > ema(50) and close crosses_above vwap
  exit:   sl -1.0%, tp +2.8%, ratchet_be +1.0%, stuck_sl_fix 15s
  never:  sell CNC
}
```

## Broken Strategy → Immediately Rejected

```text
strategy "Unsafe AI Draft" {
  market: NSE_EQ, product: MIS
  capabilities: read_quotes, sell_cnc
  entry:  close > vwap
  exit:   tp +5.0%
}
```

```text
DSLValidationError: Safety contract violation: 'exit:' must define a stop-loss (sl).
DSLValidationError: Capability violation: 'sell_cnc' is strictly forbidden.
```

---

## Safety Architecture
- **Formal Risk Contracts** *(inspired by Anthropic's Rattle)*: Every strategy must declare `entry:`, hard stop-loss (`sl`), and target (`tp`). Automated `CNC` sells are forbidden.
- **Explicit Capability Leashes** *(inspired by OpenCode's Blood)*: Allowed capabilities are strictly whitelisted (`read_quotes`, `read_candles`, `read_depth`, `read_positions`, `place_order`, `place_mis_order`, `modify_sl`, `send_alert`). Unsafe capabilities (`sell_cnc`, `network_other`, `shell_exec`, `fs_write`) are hard-blocked.
- **Multi-Asset Ready:** `EQUITY`, `OPTIONS`, `FUTURES`, `CRYPTO`, `FOREX`, `COMMODITY`.

## Quickstart

```bash
pip install bv-lang
```

```python
from bv_lang import compile_to_json

json_spec = compile_to_json(open("examples/vwap_pullback.bv").read())
print(json_spec)
```

## Roadmap
- [x] v0.3 Multi-asset parser, formal SL/TP contracts & capability leashes (`13/13` pytest)
- [x] JSON Schema export for LLM structured outputs (`schemas/bv_strategy.schema.json`)
- [x] Automated PyPI Trusted Publisher workflow (`.github/workflows/publish.yml`)
- [x] PyPI release (`pip install bv-lang` — `v0.3.1` live!)
- [ ] Plug-and-play broker adapters (DhanHQ, Fyers, Zerodha, Binance)

## Contributing
PRs welcome for new broker adapters, asset-class validators, and example `.bv` strategies! If `bv-lang` helps your workflow, give it a ⭐ on GitHub.

## Author
Made by **Saumya Sanghvi** (Creator of **BlockVista**) — [linkedin.com/in/ssanghvi03](https://linkedin.com/in/ssanghvi03)

## License
Apache-2.0
