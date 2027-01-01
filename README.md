# bv-lang

**A declarative, capability-based, safety-verified multi-asset Trading DSL (`.bv`) built for human traders and AI agents.**

- **Formal risk contracts** (inspired by Rattle): every strategy must declare `entry:`, hard stop-loss (`sl`), and target (`tp`).
- **Explicit capability leashes** (inspired by Blood): strategies declare upfront what they touch (`read_quotes`, `place_mis_order`, `modify_sl`, etc.). Unsafe capabilities (`sell_cnc`, `network_other`, `shell_exec`, `fs_write`) are hard-blocked at parse time.
- **Multi-asset:** `EQUITY`, `OPTIONS`, `FUTURES`, `CRYPTO`, `FOREX`, `COMMODITY`.

## Example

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

## Quickstart

```bash
pip install pytest
pytest -v
```

## Author
Made by **Saumya Sanghvi** — [linkedin.com/in/ssanghvi03](https://linkedin.com/in/ssanghvi03)

## License
Apache-2.0
