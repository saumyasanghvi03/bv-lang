"""Unit tests for bv-lang (.bv) Strategy DSL parser and safety contracts."""
import json
import pytest
from bv_lang import DSLValidationError, compile_to_json, parse_bv


VALID_BV = """
strategy "VWAP Pullback 1:2.8" {
  market: NSE_EQ, product: MIS
  guard:  time >= 09:25 IST, rvol >= 1.2, max_positions = 3 # opening guard
  entry:  close > ema(50) and close crosses_above vwap
  exit:   sl -1.0%, tp +2.8%, ratchet_be +1.0%, stuck_sl_fix 15s
  never:  sell CNC
}
"""


def test_parse_valid_strategy():
    spec = parse_bv(VALID_BV)
    assert spec.name == "VWAP Pullback 1:2.8"
    assert spec.market == "NSE_EQ"
    assert spec.product == "MIS"
    assert len(spec.guards) == 3
    assert "close > ema(50)" in spec.entry
    assert len(spec.exit_rules) == 4
    assert spec.never == ["sell CNC"]


def test_compile_to_json():
    out = json.loads(compile_to_json(VALID_BV))
    assert out["name"] == "VWAP Pullback 1:2.8"
    assert out["product"] == "MIS"


def test_missing_entry_rejected():
    src = """
    strategy "Bad No Entry" {
      market: NSE_EQ, product: MIS
      exit:   sl -1.0%, tp +2.0%
    }
    """
    with pytest.raises(DSLValidationError, match="entry"):
        parse_bv(src)


def test_missing_sl_rejected():
    src = """
    strategy "Bad No SL" {
      market: NSE_EQ, product: MIS
      entry:  close > vwap
      exit:   tp +2.0%
    }
    """
    with pytest.raises(DSLValidationError, match="stop-loss"):
        parse_bv(src)


def test_missing_tp_rejected():
    src = """
    strategy "Bad No TP" {
      market: NSE_EQ, product: MIS
      entry:  close > vwap
      exit:   sl -1.0%
    }
    """
    with pytest.raises(DSLValidationError, match="target"):
        parse_bv(src)


def test_cnc_auto_sell_forbidden():
    src = """
    strategy "Bad CNC Sell" {
      market: NSE_EQ, product: CNC
      entry:  sell when rsi > 70
      exit:   sl -1.0%, tp +2.0%
    }
    """
    with pytest.raises(DSLValidationError, match="CNC"):
        parse_bv(src)


def test_invalid_syntax_rejected():
    with pytest.raises(DSLValidationError, match="Expected:"):
        parse_bv("buy RELIANCE now")


def test_valid_capabilities_allowed():
    src = """
    strategy "Cap Test" {
      market: NSE_EQ, product: MIS
      capabilities: read_quotes, place_mis_order, modify_sl
      entry:  close > vwap
      exit:   sl -1.0%, tp +2.8%
    }
    """
    spec = parse_bv(src)
    assert spec.capabilities == ["read_quotes", "place_mis_order", "modify_sl"]


def test_forbidden_capability_rejected():
    src = """
    strategy "Bad Cap" {
      market: NSE_EQ, product: MIS
      capabilities: read_quotes, sell_cnc
      entry:  close > vwap
      exit:   sl -1.0%, tp +2.8%
    }
    """
    with pytest.raises(DSLValidationError, match="forbidden"):
        parse_bv(src)


def test_unknown_capability_rejected():
    src = """
    strategy "Unknown Cap" {
      market: NSE_EQ, product: MIS
      capabilities: read_quotes, hack_exchange
      entry:  close > vwap
      exit:   sl -1.0%, tp +2.8%
    }
    """
    with pytest.raises(DSLValidationError, match="unknown capability"):
        parse_bv(src)


def test_multi_asset_crypto_strategy():
    src = """
    strategy "BTC Breakout" {
      asset_class: CRYPTO
      market: BINANCE, product: SPOT
      capabilities: read_quotes, read_candles, place_order, modify_sl
      entry:  close > ema(20)
      exit:   sl -2.0%, tp +5.0%
    }
    """
    spec = parse_bv(src)
    assert spec.asset_class == "CRYPTO"
    assert spec.market == "BINANCE"


def test_unsupported_asset_class_rejected():
    src = """
    strategy "Bad Asset" {
      asset_class: MEME_MAGIC
      market: DEX, product: SPOT
      entry:  close > vwap
      exit:   sl -1.0%, tp +2.0%
    }
    """
    with pytest.raises(DSLValidationError, match="Unsupported asset_class"):
        parse_bv(src)


def test_json_schema_export():
    from bv_lang import ALLOWED_CAPABILITIES, SUPPORTED_ASSET_CLASSES, get_strategy_json_schema
    schema = get_strategy_json_schema()
    assert schema["type"] == "object"
    assert set(schema["properties"]["asset_class"]["enum"]) == SUPPORTED_ASSET_CLASSES
    assert set(schema["properties"]["capabilities"]["items"]["enum"]) == ALLOWED_CAPABILITIES
