"""zen-v3 mock participants (infrastructure tests only: they prove plumbing, not quality). They also measure request sizes so the
12-plan mock run can estimate requests and rupees per call at the real profiles' prices (cached agent prefix after the first request)."""
from __future__ import annotations

import json
import os
import re
from types import SimpleNamespace

PRICES = {"agent": {"in": 2.0, "cached": 0.10, "out": 10.0}, "caller": {"in": 0.75, "cached": 0.75, "out": 3.75}}   # $/M (Sonnet; Hydrogen ASSUMED)


class _Usage:
    def __init__(self):
        self.input_tokens = self.output_tokens = self.cached_tokens = self.reasoning_tokens = 0; self.cost_usd = 0.0


class MockV3:
    def __init__(self, role: str, sit=None, precomp=None):
        self.role, self.sit, self.precomp = role, sit, precomp or {}
        self.p = SimpleNamespace(profile=f"mock-v3-{role}")
        self.n = 0; self.log: list[dict] = []; self.called: set = set()

    async def complete(self, req):
        self.n += 1
        chars_in = len(req.system or "") + sum(len(m.content or "") for m in req.messages)
        text, calls = (self._agent(req) if self.role == "agent" else self._adjudicator(req) if self.role == "adjudicator" else self._caller(req))
        self.log.append({"in": chars_in, "system": len(req.system or ""), "out": len(text) + 40 * len(calls)})
        resp = SimpleNamespace(text=text, tool_calls=calls, usage=_Usage(), model=self.p.profile, profile=self.p.profile, raw={}, cached=False)
        from zen.live import events as LV                   # engine mock (not a provider): same request event, no ledger row
        LV.emit_request(req, rid=LV.new_req_id(), provider=SimpleNamespace(profile=self.p.profile, kind="mock-engine", cfg={}, pricing={}, params={}, model=self.p.profile),
                        resp=resp, ledger=None)
        return resp

    def _agent(self, req):
        k = sum(1 for m in req.messages if m.role == "user")
        if req.messages and req.messages[-1].role == "user" and k == 2:
            for t, x in self.precomp.items():
                if " " not in t and not t.startswith("_") and t not in self.called and isinstance(x, dict) and x.get("arguments"):
                    self.called.add(t); return "", [{"id": f"m{self.n}", "name": t, "arguments": x["arguments"]}]
        if os.environ.get("ZEN_MOCK_FLAGS") == "1" and k == 3:     # amendment 12 rehearsal: a send promise with no send (semantic flag)
            ta = "ta-IN" in (req.system or ""); retry = "PRIVATE REVISION NOTE" in (req.system or "")
            t = "இப்பவே உங்க WhatsApp-க்கு quotation அனுப்பறேன்." if ta else "मैं अभी आपको WhatsApp पर quotation भेज देती हूँ।"
            return t + ("" if retry else " [MOCK-REAL]"), []                     # first attempt: kept as real; the retry: cleared
        if "ta-IN" in (req.system or "") and os.environ.get("ZEN_CALLER_REALISM") == "1":   # amendment 10 rehearsal: Tamil mock agent
            if k >= 6: return "சரிங்க, நன்றி. நல்ல நாளா இருக்கட்டும். <end_call/>", []
            return ["வணக்கம், நான் Kovai Motors-ல இருந்து பேசறேன். சொல்லுங்க?", "சரிங்க, ஒரு நிமிஷம் பார்க்கறேன்.", "உங்க details கிடைச்சுது.",
                    "வேற ஏதாவது வேணுமா?", "சரி.", "சரிங்க."][min(k, 5)], []
        if k >= 6:
            return "जी, धन्यवाद। आपका दिन शुभ हो। <end_call/>", []
        return ["नमस्ते, मैं Awadh Motors से बोल रही हूँ। बताइए?", "जी, एक second, मैं देख लेती हूँ।", "जी, आपकी जानकारी मिल गई है।",
                "और कुछ मदद चाहिए?", "ठीक है।", "जी।"][min(k, 5)], []

    def _adjudicator(self, req):
        """amendment 12 rehearsal: answers the drift set from its label (mock_expected), clears in-run flags unless the evidence carries
        [MOCK-REAL]; ZEN_MOCK_ADJ_WRONG=1 inverts every answer (to test the drift stop rule)."""
        exp = (req.metadata or {}).get("mock_expected")
        msg = req.messages[-1].content or ""
        v = exp or ("REAL_ERROR" if "[MOCK-REAL]" in msg else "FALSE_POSITIVE")
        if os.environ.get("ZEN_MOCK_ADJ_WRONG") == "1": v = "FALSE_POSITIVE" if v == "REAL_ERROR" else "REAL_ERROR"
        return json.dumps({"verdict": v, "reason": "mock adjudicator"}), []

    def _caller(self, req):
        msg = req.messages[-1].content or ""
        m = re.search(r"LENGTH THIS TURN: (?:about (\d+)-(\d+) words|one or two words)", msg)
        if m:                                                      # amendment 10 rehearsal: a mock caller that FOLLOWS the length note
            import random as _r                                    # (it measures the plan and the channel, not a model's compliance)
            ta = "ta-IN" in (req.system or "")
            pool = (["சரி", "ஆமா", "வண்டி", "சர்வீஸ்", "நாளைக்கு", "காலையில", "பண்ணலாம்", "இல்ல", "எனக்கு", "வேணும்", "booking", "date"] if ta else
                    ["हाँ", "जी", "गाड़ी", "सर्विस", "कल", "सुबह", "करवा", "देंगे", "नहीं", "मुझे", "चाहिए", "booking", "date"])
            r = _r.Random(msg[-200:]); lo, hi = (int(m.group(1)), int(m.group(2))) if m.group(1) else (1, 2)
            return " ".join(r.choice(pool) for _ in range(r.randint(lo, hi))), []
        if "phone is ringing" in msg: return "हैलो?", []
        if re.search(r"number|id|नंबर", msg, re.I): return "मेरा नंबर BK-1042 है।", []
        return "हाँ जी, बताइए।", []


def estimate(agent: MockV3, caller: MockV3) -> dict:
    """requests and estimated USD / INR for one call at the real profiles' prices (agent system prompt cached after its first request)."""
    def cost(m, pr, cached_prefix: bool):
        usd = 0.0
        for i, r in enumerate(m.log):
            sys_t = r["system"] / 3.2; rest_t = (r["in"] - r["system"]) / 3.2; out_t = r["out"] / 3.2 + 120   # + reasoning allowance
            sys_price = pr["cached"] if (cached_prefix and i > 0) else pr["in"]
            usd += (sys_t * sys_price + rest_t * pr["in"] + out_t * pr["out"]) / 1e6
        return usd
    a, c = cost(agent, PRICES["agent"], True), cost(caller, PRICES["caller"], False)
    return {"requests": {"agent": agent.n, "caller": caller.n}, "est_usd": round(a + c, 4), "est_inr": round((a + c) * 100, 2),
            "assumption": "chars/3.2 tokens; +120 output tokens per request for reasoning; Hydrogen price ASSUMED"}
