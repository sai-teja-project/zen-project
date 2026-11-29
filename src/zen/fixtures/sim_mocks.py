"""Mock participants for offline tests of zen.simulation. Deterministic programs; they prove plumbing only and say
nothing about any model's conversation quality. Each handler records the last request it received (for payload
inspection in tests)."""
from __future__ import annotations

import json
import re

LAST: dict[str, object] = {}
LOG: dict[str, list] = {"customer": [], "agent": [], "director": [], "author": [], "realiser": []}
SUFFIX_FACT = "SUFFIX_ONLY_FACT_7731"


def _turn(req) -> int:
    m = re.search(r"-(\d+)(?:-\d+)?$", str(req.metadata.get("ref", "")))
    return int(m.group(1)) if m else 0


def customer(req, cfg):
    LAST["customer"] = req; LOG["customer"].append(req)
    if req.stage == "customer_listen":
        m = re.search(r"-listen-(\d+)-(\d+)$", str(req.metadata.get("ref", "")))
        t, seg = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        if t == 1 and seg == 0:                        # cut in during the first segment of the agent's second line
            return {"text": json.dumps({"mode": "interrupt", "utterance": "रुकिए, पहले बताइए कितना लगेगा"})}
        return {"text": json.dumps({"mode": "keep_listening", "utterance": ""})}
    t = _turn(req)
    if t >= 3:
        return {"text": json.dumps({"mode": "hang_up", "utterance": "ठीक है, मैं घर पर बात करके बताता हूँ",
                                    "state_update": {"decision": "deferred: must ask spouse"}})}
    if t == 2:
        return {"text": json.dumps({"mode": "silent", "utterance": "", "state_update": {}})}
    return {"text": json.dumps({"mode": "reply", "utterance": "हाँ, Creta के लिए EMI पता करना था",
                                "state_update": {"learned": ["agent asked about the car"], "trust": "unchanged"}})}


def agent(req, cfg):
    LAST["agent"] = req; LOG["agent"].append(req)
    t = _turn(req)
    has_tool_result = any(m.role == "tool" for m in req.messages)
    if t == 1 and req.tools and not has_tool_result:
        tool = req.tools[0]
        args = {k: "Creta" if "model" in k else "SX" if "variant" in k else "Pune" if "city" in k else "X"
                for k in (tool.get("parameters", {}).get("required") or [])}
        return {"text": "", "tool_calls": [{"id": "tc-mock", "name": tool["name"], "arguments": args}]}
    if t >= 4:
        return {"text": "ठीक है, धन्यवाद। <end_call/>"}
    if t == 1:                                         # consequential fact ONLY in the later (undelivered) segments
        return {"text": "जी, Creta SX का on-road price मैंने देख लिया है, अभी बताता हूँ। उसके बाद exchange की बात करेंगे, "
                        f"और एक ज़रूरी बात, offer {SUFFIX_FACT} सिर्फ आज तक है।"}
    return {"text": "नमस्ते, मैं Rohit बोल रहा हूँ, बताइए कैसे मदद करूँ?" if t == 0 else "जी, मैं चेक कर रहा हूँ, एक मिनट रुकिए।"}


def director(req, cfg):
    LAST["director"] = req; LOG["director"].append(req)
    t = _turn(req)
    m = re.search(r'"id": "([^"]+)"', req.messages[-1].content)
    return {"text": json.dumps({"fire": m.group(1) if (m and t == 1) else None, "reason": "mock"})}


def author(req, cfg):
    LAST["author"] = req; LOG["author"].append(req)
    return {"text": json.dumps({"turns": [
        {"speaker": "agent", "text": "नमस्ते, बताइए कैसे मदद करूँ?"},
        {"speaker": "customer", "text": "Creta का EMI जानना था", "mode": "reply"},
        {"speaker": "agent", "text": "जी, down payment कितना रखना चाहेंगे और कितने साल के लिए?"},
        {"speaker": "customer", "text": "रुकिए", "mode": "interrupt", "interrupt_after_words": 2},
        {"speaker": "customer", "text": "घर पर पूछ के बताता हूँ", "recognised": "घर पर पूछ के बताता", "mode": "reply"},
        {"speaker": "agent", "text": "ठीक है। <end_call/>"}], "ended_by": "agent"})}


def realiser(req, cfg):
    LAST["realiser"] = req; LOG["realiser"].append(req)
    said = re.search(r"Caller said: (.*)\n", req.messages[-1].content)
    return {"text": json.dumps({"recognised": said.group(1) if said else "", "reason": "mock: unchanged"})}
