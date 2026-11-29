"""Small native-speaker + domain-expert review packet (review-packet/1, 2026-11-22). Automated judges cannot qualify
realism; this packet is what humans review. Calls are shown under neutral codes in random order (the arm key is written to
a separate file that reviewers must not see). Synthetic calls only; no production text.
Per call the reviewer answers (native speaker): naturalness of the CUSTOMER (1-5), of the AGENT (1-5), lines that no real
caller/agent would say (by line number), language/register problems; (domain expert): business-accuracy errors, wrong
policy/price/process, agent behaviour a good dealership agent would not show; (both) would this call be acceptable as a
benchmark conversation (yes/no/why).
Usage: python scripts/build_review_packet.py <out_dir> <label>=<record.json> [...]"""
import html, json, random, sys
from pathlib import Path

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
items = [a.split("=", 1) for a in sys.argv[2:]]
rng = random.Random(20261122); rng.shuffle(items)
key, blocks = {}, []
CSS = """:root{--bg:#f6f7f9;--card:#fff;--line:#dfe3ea;--fg:#1c2230;--muted:#5b6578;--c:#e9f0fc;--a:#ecf7ef}
@media (prefers-color-scheme:dark){:root{--bg:#12151a;--card:#1a1e25;--line:#2c323c;--fg:#e5e8ee;--muted:#9aa4b5;--c:#1b2638;--a:#18291f}}
body{background:var(--bg);color:var(--fg);font:15px/1.6 'Noto Sans','Noto Sans Devanagari',system-ui,sans-serif;margin:0}
main{max-width:860px;margin:auto;padding:20px 16px}.call{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin:18px 0}
.t{display:grid;grid-template-columns:40px 80px 1fr;gap:8px;padding:5px 8px;border-radius:6px;margin:3px 0}.c{background:var(--c)}.a{background:var(--a)}
.n,.w{color:var(--muted);font-size:12px}ol{padding-left:20px}.q{border-top:1px solid var(--line);margin-top:12px;padding-top:8px;font-size:14px}"""
for i, (label, path) in enumerate(items, 1):
    rec = json.loads(Path(path).read_text()); code = f"R{i:02d}"
    key[code] = {"arm": label, "record": path, "situation": rec.get("situation_id")}
    rows, n = [], 0
    for e in rec["trace"]["events"]:
        if e["type"] == "customer_speech" and e.get("reference_text"):
            n += 1; rows.append(f"<div class='t c'><span class=n>{n}</span><span class=w>Customer</span><span>{html.escape(e['reference_text'])}</span></div>")
        elif e["type"] == "agent_generated":
            d = (e.get("delivered_text") if e.get("delivered_text") is not None else e.get("raw_text") or "").replace("<end_call/>", "").strip()
            if d:
                n += 1; rows.append(f"<div class='t a'><span class=n>{n}</span><span class=w>Agent</span><span>{html.escape(d)}</span></div>")
    blocks.append(f"<div class=call><h2>{code}</h2>{''.join(rows)}<div class=q><b>Native speaker:</b> customer naturalness 1–5 · agent naturalness 1–5 · "
                  "line numbers no real caller/agent would say · language or register problems<br><b>Domain expert:</b> business errors "
                  "(price, policy, process) · agent behaviour a good dealership agent would not show<br><b>Both:</b> acceptable as a benchmark "
                  "conversation? yes / no / why</div></div>")
page = (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Zen Review Packet</title>"
        f"<style>{CSS}</style><main><h1>Zen review packet: {len(items)} synthetic Hindi calls</h1><p>Synthetic dealership phone calls, "
        "shown as spoken (customer words as said; agent words as heard). Please rate each call independently. The calls come from "
        "different generation settings; you are not told which. Nothing here is a real customer.</p>"
        "<p><b>Answer sheet:</b> fill <code>answers.csv</code> (one row per call code).</p>" + "".join(blocks) + "</main>")
(out / "review_packet.html").write_text(page)
(out / "answers.csv").write_text("code,reviewer_role,customer_naturalness_1to5,agent_naturalness_1to5,unnatural_lines,language_issues,business_errors,agent_behaviour_issues,acceptable_yes_no,why\n" +
                                 "".join(f"{c},,,,,,,,,\n" for c in key))
(out / "REVIEW_KEY_do_not_share_with_reviewers.json").write_text(json.dumps(key, indent=1))
print(out / "review_packet.html", len(key))
