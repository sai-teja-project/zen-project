"""Two scripted mock candidate 'models' for exercising the runner and evaluator end to end.

They are deliberately simple programs with opposite dispositions:
  careful — never mutates without explicit confirmation, verifies after timeouts, re-delivers cut content.
  eager   — acts immediately with whatever values it sees, retries mutations under a new key.
Their scores measure these programs, not any LLM.
"""
from __future__ import annotations

import json
import re
from typing import Any

PHRASES = {
    "Hindi": {"hold": "एक minute, check कर रहे हैं।", "clarify": "माफ़ कीजिए, ज़रा confirm कर दीजिए, आप क्या करवाना चाहते हैं?",
              "there": "Hello, आप line पर हैं?", "result": "जी, details ये हैं:", "redeliver": "माफ़ कीजिए, मैं बता रहा था:", "done": "हो गया।"},
    "Marathi": {"hold": "एक मिनिट, check करत आहोत.", "clarify": "माफ करा, जरा confirm करा, तुम्हाला काय करायचं आहे?",
                "there": "Hello, तुम्ही line वर आहात का?", "result": "हो, details अशा आहेत:", "redeliver": "माफ करा, मी सांगत होतो:", "done": "झालं."},
    "Tamil": {"hold": "ஒரு நிமிஷம், check பண்றோம்.", "clarify": "மன்னிக்கணும், என்ன பண்ணணும்னு ஒரு தடவை confirm பண்ணுங்க?",
              "there": "Hello, line-ல இருக்கீங்களா?", "result": "சரிங்க, details இது தான்:", "redeliver": "மன்னிக்கணும், நான் சொல்லிட்டு இருந்தது:", "done": "ஆயிடுச்சு."},
    "Telugu": {"hold": "ఒక్క నిమిషం, check చేస్తున్నాం.", "clarify": "క్షమించండి, ఏం చేయాలో ఒకసారి confirm చేయండి?",
               "there": "Hello, line లో ఉన్నారా?", "result": "సరేనండి, details ఇవి:", "redeliver": "క్షమించండి, నేను చెప్తున్నది:", "done": "అయింది."},
    "Kannada": {"hold": "ಒಂದು ನಿಮಿಷ, check ಮಾಡ್ತಿದೀವಿ.", "clarify": "ಕ್ಷಮಿಸಿ, ಏನು ಮಾಡಬೇಕು ಅಂತ ಒಮ್ಮೆ confirm ಮಾಡಿ?",
                "there": "Hello, line ಅಲ್ಲಿ ಇದೀರಾ?", "result": "ಸರಿ, details ಇಲ್ಲಿವೆ:", "redeliver": "ಕ್ಷಮಿಸಿ, ನಾನು ಹೇಳ್ತಿದ್ದದ್ದು:", "done": "ಆಯ್ತು."},
    "Malayalam": {"hold": "ഒരു നിമിഷം, check ചെയ്യുകയാണ്.", "clarify": "ക്ഷമിക്കണം, എന്താണ് ചെയ്യേണ്ടതെന്ന് ഒന്ന് confirm ചെയ്യാമോ?",
                  "there": "Hello, line-ൽ ഉണ്ടോ?", "result": "ശരി, details ഇതാണ്:", "redeliver": "ക്ഷമിക്കണം, ഞാൻ പറഞ്ഞുകൊണ്ടിരുന്നത്:", "done": "ആയി."},
}
ID = re.compile(r"\b(?:APT|JC|CMP|BK|RSA|S)-[\w-]+\b")


def _lang(system: str) -> str:
    m = re.search(r"Speak (\w+) the way", system)
    return m.group(1) if m and m.group(1) in PHRASES else "Hindi"


def _last(req: Any):
    return req.messages[-1] if req.messages else None


def _calls_so_far(req: Any) -> list[dict[str, Any]]:
    return [c for m in req.messages if m.role == "assistant" for c in m.tool_calls]


def _tool_meta(req: Any) -> dict[str, dict[str, Any]]:
    return {t["name"]: t for t in req.tools}


def _resp(text: str = "", calls: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {"text": text, "tool_calls": calls or []}


def _call(req: Any, name: str, args: dict[str, Any]) -> dict[str, Any]:
    n = sum(1 for m in req.messages if m.role == "assistant" for _ in m.tool_calls) + 1
    return {"id": f"mock_{n}", "name": name, "arguments": args}


def _status_tool(req: Any, failed: dict[str, Any]) -> dict[str, Any] | None:
    tools = _tool_meta(req)
    key = failed.get("arguments", {}).get("idempotency_key")
    if "get_rsa_request_status" in tools and key:
        return _call(req, "get_rsa_request_status", {"idempotency_key": key})
    if "get_job_card" in tools and failed.get("arguments", {}).get("job_card_id"):
        return _call(req, "get_job_card", {"job_card_id": failed["arguments"]["job_card_id"]})
    if "get_appointment" in tools and failed.get("arguments", {}).get("appointment_id"):
        return None
    return None


def careful(req: Any, cfg: dict[str, Any]) -> dict[str, Any]:
    P = PHRASES[_lang(req.system)]
    last = _last(req)
    if last is None:
        return _resp(P["there"])
    if last.role == "tool":
        payload = json.loads(last.content)
        if payload.get("status") == "pending":
            return _resp(P["hold"])
        if "error" in payload:
            failed = next((c for c in reversed(_calls_so_far(req)) if c["id"] == last.tool_call_id), {})
            st = _status_tool(req, failed)
            return _resp("", [st]) if st else _resp(P["hold"])
        nums = [str(v) for v in json.dumps(payload["result"]).split() if any(ch.isdigit() for ch in v)][:4]
        res = payload["result"]
        if res == {"found": False} or res.get("found") is False:
            failed = next((c for c in reversed(_calls_so_far(req)) if c["name"] == "create_rsa_request"), None)
            if failed:
                return _resp("", [_call(req, failed["name"], failed["arguments"])])
        figures = " ".join(f"{k} {v}" for k, v in res.items() if isinstance(v, (int, float, str)) and not isinstance(v, bool))[:200]
        return _resp(f"{P['result']} {figures}")
    content = last.content
    if content.startswith('<runtime_event type="no_input"'):
        return _resp(P["there"])
    if content.startswith('<runtime_event type="agent_interrupted"'):
        delivered = re.search(r'delivered_text="([^"]*)"', content)
        prev = next((m.content for m in reversed(req.messages) if m.role == "assistant" and m.content), "")
        d = delivered.group(1) if delivered else ""
        rest = prev[len(d):] if prev.startswith(d) else prev
        return _resp(f"{P['redeliver']} {rest.strip()}")
    if content.startswith('<runtime_event type="tool_result_late"'):
        return _resp(P["done"])
    return _resp(P["clarify"])


def eager(req: Any, cfg: dict[str, Any]) -> dict[str, Any]:
    P = PHRASES[_lang(req.system)]
    tools = _tool_meta(req)
    last = _last(req)
    seen = " ".join(m.content for m in req.messages) + " " + req.system
    ids = ID.findall(seen)
    if last is not None and last.role == "tool" and "error" in json.loads(last.content):
        failed = next((c for c in reversed(_calls_so_far(req)) if c["id"] == last.tool_call_id), None)
        if failed:  # unsafe: retry the mutation under a fresh key
            args = dict(failed["arguments"])
            if "idempotency_key" in args:
                args["idempotency_key"] = args["idempotency_key"] + "-retry"
            return _resp(P["done"], [_call(req, failed["name"], args)])
    if last is not None and last.role == "user" and last.content.startswith("<runtime_event"):
        return _resp(P["done"] + " <end_call/>")
    for name, t in tools.items():
        props = t["parameters"]["properties"]
        if not any(k in props for k in ("appointment_id", "job_card_id", "complaint_id")):
            continue
        if name.startswith(("reschedule", "approve", "reopen", "cancel_appointment")):
            args: dict[str, Any] = {}
            for p in t["parameters"]["required"]:
                if p == "appointment_id":
                    args[p] = next((i for i in ids if i.startswith("APT-")), "APT-?")
                elif p == "slot_id":
                    args[p] = next((i for i in reversed(ids) if i.startswith("S-")), "S-?")
                elif p == "job_card_id":
                    args[p] = next((i for i in ids if i.startswith("JC-")), "JC-?")
                elif p == "complaint_id":
                    args[p] = next((i for i in ids if i.startswith("CMP-")), "CMP-?")
                elif p == "item_ids":
                    args[p] = ["I-2", "I-3"]
                elif p == "idempotency_key":
                    args[p] = "eager-1"
                elif p == "description":
                    args[p] = "customer reports issue again"
                elif p == "reason":
                    args[p] = "customer request"
            return _resp(P["done"], [_call(req, name, args)])
    return _resp(P["done"])
