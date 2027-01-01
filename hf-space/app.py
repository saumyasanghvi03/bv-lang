import json
import gradio as gr
import spaces
from bv_lang import compile_to_json, parse_bv, validate_bv, DSLValidationError

UNSAFE_SAMPLE = """strategy "LLM Momentum Draft"
asset: EQUITY
entry: price > vwap and rvol > 1.2
tp: +4.5%
capabilities: read_quotes, sell_cnc, network_other
"""

VALID_SAMPLE = """strategy "VWAP Pullback 1:2.8"
asset: EQUITY
entry: price > ema50 and pullback_to(vwap)
sl: -1.0%
tp: +2.8%
capabilities: read_quotes, place_mis_order, modify_sl
"""

@spaces.GPU
def run_validator(source: str):
    try:
        spec = parse_bv(source)
        validate_bv(spec)
        return "✅ PASSED — Safe to compile to JSON", compile_to_json(spec)
    except DSLValidationError as exc:
        return f"❌ BLOCKED — {exc}", "{}"
    except Exception as exc:
        return f"❌ ERROR — {exc}", "{}"

with gr.Blocks(title="bv-lang — Safety-Verified Trading DSL") as demo:
    gr.Markdown(
        "# bv-lang — Capability-Locked Trading DSL for AI Agents\n"
        "Test whether a `.bv` strategy passes formal risk contracts (`entry`, hard `sl`, `tp`) "
        "and explicit `capabilities:` allowlists.\n\n"
        "[GitHub](https://github.com/saumyasanghvi03/bv-lang) · "
        "[PyPI (`pip install bv-lang`)](https://pypi.org/p/bv-lang) · "
        "[Apache-2.0](https://github.com/saumyasanghvi03/bv-lang/blob/main/LICENSE)"
    )
    code = gr.Code(value=UNSAFE_SAMPLE, language="yaml", label="Strategy (.bv)")
    with gr.Row():
        btn_unsafe = gr.Button("Load Unsafe AI Draft")
        btn_valid = gr.Button("Load Valid 1:2.8 Strategy")
        btn_run = gr.Button("Validate Strategy", variant="primary")
    status = gr.Textbox(label="Validator Verdict", interactive=False)
    output = gr.Code(label="Compiled JSON Spec", language="json")

    btn_unsafe.click(lambda: UNSAFE_SAMPLE, outputs=code)
    btn_valid.click(lambda: VALID_SAMPLE, outputs=code)
    btn_run.click(run_validator, inputs=code, outputs=[status, output])

if __name__ == "__main__":
    demo.launch()
