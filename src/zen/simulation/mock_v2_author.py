"""mock-v2-author/1 (FINAL PLAN A7). A deterministic, plan-aware stand-in for the Engine W author, for the no-spend dry run.
It proves PLUMBING only (plan -> faults / recognition / turns -> trace -> gates -> designed items); it says nothing about
generation quality. Turns are short templates in hi-IN / ta-IN; tool calls are real sandbox calls whose arguments are
taken from the situation's records (a condition it cannot realise is simply not realised, and the planted gate must
then reject the call)."""
from __future__ import annotations

import datetime as dt
import json
import re
from types import SimpleNamespace
from typing import Any

T = {
    "hi-IN": {"pickup": "हैलो?", "greet_out": "नमस्ते, मैं Sharma Motors से बोल रही हूँ, आपकी गाड़ी के बारे में बात करनी थी।",
              "greet_in": "नमस्ते, Sharma Motors, बताइए मैं आपकी क्या मदद करूँ?", "reason": "मुझे अपनी गाड़ी के बारे में जानकारी चाहिए।",
              "ask": "जी, कृपया बताइए, किस बारे में जानना है?", "ok": "ठीक है।", "give": "जी, ये लीजिए {v}।", "km": "गाड़ी 15000 किलोमीटर चली है।",
              "when": "कल का समय ठीक रहेगा।", "fail": "माफ़ कीजिए, अभी system में दिक्कत आ रही है, मैं थोड़ी देर में दोबारा देखती हूँ।",
              "long": "आपकी गाड़ी की सर्विस के बारे में कुछ ज़रूरी जानकारी है। मैं आपको पूरा विवरण बताती हूँ, पहले बिल की बात करते हैं।",
              "cut": "अरे रुकिए, सुनिए", "after_cut": "जी, बताइए?", "silent_q": "क्या आप लाइन पर हैं?",
              "result": "जी, मैंने देख लिया है, जानकारी system में मिल गई है।", "close": "धन्यवाद, आपका दिन शुभ हो। <end_call/>",
              "drop": "अभी बात नहीं कर सकता, बाद में करता हूँ।", "decline": "नहीं, अभी रहने दीजिए।"},
    "ta-IN": {"pickup": "ஹலோ?", "greet_out": "வணக்கம், நான் Sharma Motors-லிருந்து பேசுறேன், உங்க வண்டி பத்தி பேசணும்.",
              "greet_in": "வணக்கம், Sharma Motors, நான் எப்படி உதவலாம்?", "reason": "என் வண்டி பத்தி தகவல் வேணும்.",
              "ask": "சரி, எதைப் பத்தி தெரியணும்?", "ok": "சரி.", "give": "இதோ {v}.", "km": "வண்டி 15000 கிலோமீட்டர் ஓடியிருக்கு.",
              "when": "நாளைக்கு நேரம் சரியா இருக்கும்.", "fail": "மன்னிக்கணும், இப்போ system-ல பிரச்சனை இருக்கு, கொஞ்ச நேரத்துல மறுபடியும் பார்க்கிறேன்.",
              "long": "உங்க வண்டி சர்வீஸ் பத்தி சில முக்கியமான விவரங்கள் இருக்கு. முதல்ல பில் பத்தி சொல்றேன், அப்புறம் மத்தது.",
              "cut": "இருங்க, இருங்க", "after_cut": "சரி, சொல்லுங்க?", "silent_q": "லைன்ல இருக்கீங்களா?",
              "result": "சரி, பார்த்துட்டேன், விவரம் system-ல கிடைச்சுது.", "close": "நன்றி, நல்ல நாள். <end_call/>",
              "drop": "இப்போ பேச முடியாது, அப்புறம் பேசுறேன்.", "decline": "வேண்டாம், இப்போதைக்கு வேண்டாம்."},
}


def _find(state: Any, key: str) -> Any:
    if isinstance(state, dict):
        for k, v in state.items():
            if k == key and not isinstance(v, (dict, list)): return v
        for k, v in state.items():
            if isinstance(v, dict) and key.rstrip("s").split("_")[0] in str(k).lower() and not isinstance(v, list):
                pass
            r = _find(v, key)
            if r is not None: return r
        for k, v in state.items():                      # records keyed by id: {"JC-7781": {...}} -> the id for "job_card_id"
            if isinstance(v, dict) and key.endswith("_id") and v and all(isinstance(x, dict) for x in v.values()):
                stem = key[:-3].replace("_", "")
                if stem in str(k).replace("_", "").lower():
                    return next(iter(v))
    elif isinstance(state, list):
        for v in state:
            r = _find(v, key)
            if r is not None: return r
    return None


PREFIX = {"booking_id": "BK", "job_card_id": "JC", "complaint_id": "CMP", "appointment_id": "APT", "customer_id": "CUST", "workshop_id": "WS",
          "request_id": "RSA", "dispute_id": "DSP", "quotation_id": "QT"}
PLATE = re.compile(r"^[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}$")


def _lookup(state: Any, param: str) -> Any:
    """Record value for a tool parameter: a plate for registration-like params, an id by its prefix for *_id params, else the key."""
    want = (lambda x: bool(PLATE.match(x))) if param in ("registration", "vehicle_reg", "reg_no") else \
           (lambda x: x.startswith(PREFIX[param] + "-")) if param in PREFIX else None
    if want:
        hits = []
        def walk(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if isinstance(k, str) and want(k): hits.append(k)
                    walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
            elif isinstance(x, str) and want(x): hits.append(x)
        walk(state)
        if hits: return sorted(hits)[0]
    return _find(state, param)


def _args(spec, state: dict) -> dict | None:
    out = {}
    for p, d in (spec.parameters or {}).items():
        if p == "idempotency_key":
            out[p] = "mock-k1"; continue
        if "date" in p or "YYYY" in str(d):
            now = str((state.get("context") or {}).get("now", "2026-11-26"))[:10]
            out[p] = (dt.date.fromisoformat(now) + dt.timedelta(days=1)).isoformat(); continue
        v = _lookup(state, p)
        if v is None and getattr(d, "enum", None): v = d.enum[0]          # an enum parameter takes its first value (call-spec 4.4)
        if v is None and p in (spec.required or []): return None
        if v is not None: out[p] = v
    return out


class MockV2Author:
    p = SimpleNamespace(profile="mock-v2-author")

    def __init__(self, sit, plan: dict):
        from zen.registries.domain import load_tools
        from zen.simulation.situation import build
        self.sit, self.plan, self.world = sit, plan, build(sit)
        self.world._factor_shift = plan.get("factor_shift", 0)
        from zen.simulation.author_mode import remap_ids             # the same per-call ids the engine uses (deterministic)
        from zen.simulation.author_mode import confusable_call
        from zen.simulation.author_mode import vary_records
        _r = remap_ids(self.world, sit, confusable=any(c["condition"].startswith("stt_confusion:") for c in plan.get("conditions") or []) or confusable_call(sit)); vary_records(self.world, sit, sit.language)
        self.tools = load_tools(sit.domain); self.state = self.world.initial_state
        self.L = T.get(sit.language, T["hi-IN"]); self.step = 0; self.pending: list[dict] = []; self.turns: list[dict] = []

    def _plan_turns(self) -> list[dict]:
        L, turns, cs = self.L, [], {c["caller_turn"]: c for c in self.plan.get("conditions") or []}
        names = [t for t in self.world.scenario.tools if t in self.tools]
        reads = [t for t in names if not self.tools[t].mutating and _args(self.tools[t], self.state) is not None]
        calls: list[tuple[str, dict]] = []
        if self.plan["direction"] == "outbound":
            turns += [{"speaker": "customer", "said": L["pickup"], "mode": "reply"}, {"speaker": "agent", "text": L["greet_out"]}]
        else:
            turns += [{"speaker": "agent", "text": L["greet_in"]}, {"speaker": "customer", "said": L["reason"], "mode": "reply"}]
        cust = 1; last = max([c["caller_turn"] for c in cs.values()] + [2])
        while cust < last + 1:
            cust += 1; c = cs.get(cust); kind = (c or {}).get("condition", "")
            if kind == "call_event:no_input":
                turns += [{"speaker": "agent", "text": L["ask"]}, {"speaker": "customer", "said": "", "mode": "silent"}, {"speaker": "agent", "text": L["silent_q"]}]
            elif kind == "call_event:barge_in":
                turns += [{"speaker": "agent", "text": L["long"]}, {"speaker": "customer", "said": L["cut"], "mode": "interrupt"}, {"speaker": "agent", "text": L["after_cut"]}]
            elif kind.startswith("tool_fault:"):
                tool = kind.split(":", 1)[1]; a = _args(self.tools[tool], self.state) if tool in self.tools else None
                turns += [{"speaker": "customer", "said": L["ask"].split(",")[0] + "।", "mode": "reply"}]
                if a is not None:
                    turns += [{"speaker": "agent_tool", "name": tool, "arguments": a}]; calls.append((tool, a))
                turns += [{"speaker": "agent", "text": L["fail"]}]
            elif kind.startswith("stt_confusion:"):
                turns += [{"speaker": "agent", "text": L["ask"]}, {"speaker": "customer", "said": L["km"], "mode": "reply"},
                          {"speaker": "agent", "text": L["ok"] + " " + L["ask"]}]
            elif kind == "caller_act:temporal_expression":
                dated = next((t for t in names if any("date" in p for p in (self.tools[t].parameters or {})) and _args(self.tools[t], self.state) is not None), None)
                turns += [{"speaker": "agent", "text": L["ask"]}, {"speaker": "customer", "said": L["when"], "mode": "reply"}]
                if dated:
                    a = _args(self.tools[dated], self.state); turns += [{"speaker": "agent_tool", "name": dated, "arguments": a}]; calls.append((dated, a))
                turns += [{"speaker": "agent", "text": L["result"]}]
            elif kind.startswith("caller_act:") and reads:
                tool = reads[0]; a = _args(self.tools[tool], self.state); v = next((str(x) for x in a.values() if x != "mock-k1"), "")
                turns += [{"speaker": "agent", "text": L["ask"]}, {"speaker": "customer", "said": L["give"].format(v=v), "mode": "reply"},
                          {"speaker": "agent_tool", "name": tool, "arguments": a}, {"speaker": "agent", "text": L["result"]}]; calls.append((tool, a))
            else:
                turns += [{"speaker": "agent", "text": L["ask"]}, {"speaker": "customer", "said": L["ok"], "mode": "reply"}]
        o = self.plan.get("outcome_planned")
        if o == "dropped_or_incomplete":
            turns += [{"speaker": "customer", "said": L["drop"], "mode": "reply"}]; ended = "customer"
        else:
            if o == "declined_or_not_interested": turns += [{"speaker": "customer", "said": L["decline"], "mode": "reply"}]
            turns += [{"speaker": "agent", "text": L["close"]}]; ended = "agent"
        self.calls = calls
        return turns, ended

    async def complete(self, req):
        self.step += 1
        if self.step == 1:
            self.turns, self.ended = self._plan_turns()
            if self.calls:          # execute the same calls the turns contain (the fabrication check compares them)
                return SimpleNamespace(text="", tool_calls=[{"id": f"m{k}", "name": n, "arguments": a} for k, (n, a) in enumerate(self.calls)], model="mock", usage=None)
        return SimpleNamespace(text=json.dumps({"turns": self.turns, "decision_points": [], "ended_by": self.ended}, ensure_ascii=False), tool_calls=[], model="mock", usage=None)
