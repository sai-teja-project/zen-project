"""cost-ladder/1 (owner 2026-12-01; model only, no calls). Cumulative projection of cost per trace from the GOLD-T5 ledger breakdown.

Every assumption is a named constant below; the vertical-slice A/B replaces them with measurements. ₹100/$ (zen.providers.costs).
Usage: cost_ladder.py <cost_gold_t5.json>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

INR = 100.0
CALLS, SPOTLESS_OFFICIAL, SPOTLESS_ADJUDICATED, TARGET_INR = 12, 7, 5, 15.0
CALLER_STABLE, CALLER_REQ = 0.89, 11.17      # measured: stable share of caller input; caller requests per call
CACHE_WRITE, CACHE_READ = 1.25, 0.10         # Anthropic 5-minute TTL multipliers (conservative read)
BATCH = 0.50
LENGTH = 17 / 21                             # production median / GOLD-T5 median turns
CALLER_RETRY_SHARE = 17 / 134                # 'answer the question first' retries / caller requests
ADJ_ESCALATE, AUDIT_ESCALATE = 0.20, 0.40    # ASSUMED share escalated to Opus
SONNET_VS_OPUS, FLASH_VS_OPUS = 0.40, 0.15   # configured price ratios (2/10 and 0.75/3.75 against 5/25)
AUDIT_SAMPLED = 0.50                         # ASSUMED share still audited (all flagged + random)
AGENT_LOW_THINKING_SAVE, AGENT_SMALL = 0.60, 0.33   # ASSUMED reasoning tokens cut; flash-lite / flash price ratio (0.25/0.75, 1.5/3.75)


def ladder(b: dict) -> list[dict]:
    c = {k: v["cost_usd"] / CALLS for k, v in b["components"].items()}
    c["other"] = c.pop("tightener", 0) + c.pop("planner", 0) + c.pop("canary", 0)
    caller_in_price = 5.0
    rows: list[dict] = []

    def row(name: str, risk: str) -> None:
        t = sum(c.values()) * INR
        rows.append({"step": name, "inr_attempt": round(t, 2), "inr_spotless": round(t * CALLS / SPOTLESS_OFFICIAL, 2),
                     "inr_spotless_adjudicated": round(t * CALLS / SPOTLESS_ADJUDICATED, 2), "risk": risk})

    row("0 baseline (GOLD-T5 as run)", "-")
    tin = b["components"]["caller"]["input_tokens"] / CALLS * caller_in_price / 1e6
    out = c["caller"] - tin
    c["caller"] = tin * ((1 - CALLER_STABLE) + CALLER_STABLE * (CACHE_WRITE + (CALLER_REQ - 1) * CACHE_READ) / CALLER_REQ) + out
    row("1 caching (caller prefix)", "none for quality; the proxy path may not pass cache_control (verify in the pilot)")
    for k in ("adjudication", "audit", "drift_check"): c[k] *= BATCH
    row("2 Batch API (adjudication, audit, drift)", "none for quality; slower; the proxy may not offer batches (verify)")
    for k in ("caller", "agent"): c[k] *= LENGTH
    row("3 production-length calls", "medium: early closes could lower outcome fidelity and realisation")
    c["caller"] *= 1 - CALLER_RETRY_SHARE
    row("4 fewer retries (caller question guard)", "low-medium: a caller may skip the asked detail; it is a gate change (amendment)")
    c["drift_check"] = 0.0
    row("5 drift check once per adjudicator version", "low: provider-side model drift seen later (versions are not exposed)")
    c["adjudication"] *= SONNET_VS_OPUS / 3 + ADJ_ESCALATE
    c["audit"] *= SONNET_VS_OPUS + AUDIT_ESCALATE
    row("6 escalating adjudication and audit", "medium: missed defects; recall must be 100% unchanged on the 33 labelled cases")
    c["caller"] *= SONNET_VS_OPUS
    row("7a Sonnet caller", "medium: caller realism (ref2 ranges)")
    c["caller"] *= FLASH_VS_OPUS / SONNET_VS_OPUS
    row("7b Flash-class caller", "high: realism; same family as the gold agent (self-play bias)")
    c["audit"] *= AUDIT_SAMPLED
    row("8 sampled audit", "high: unaudited calls cannot be called spotless under the current definition; GOLD-T5 detectors already missed 2")
    agent_out = b["components"]["agent"]["output_tokens"] / CALLS * 3.75 / 1e6 * LENGTH
    c["agent"] -= agent_out * (b["components"]["agent"]["reasoning_tokens"] / b["components"]["agent"]["output_tokens"]) * AGENT_LOW_THINKING_SAVE
    row("9a gold agent: lower thinking", "highest: changes the reference data itself")
    c["agent"] *= AGENT_SMALL
    row("9b gold agent: smaller model", "highest: changes the reference data itself")
    return rows


def main() -> None:
    rows = ladder(json.loads(Path(sys.argv[1]).expanduser().read_text()))
    print("| Step (cumulative) | ₹/attempt | ₹/spotless (7/12) | ₹/spotless (5/12) | Quality risk |\n|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['step']} | {r['inr_attempt']} | {r['inr_spotless']} | {r['inr_spotless_adjudicated']} | {r['risk']} |")


if __name__ == "__main__":
    main()
