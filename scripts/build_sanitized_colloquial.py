"""Build the SANITIZED colloquial retrieval resource from the restricted raw corpus (2026-11-19).
Keeps only entries that pass zen.linguistics.guidance.valid_example (language, script, role, structural issues,
identifier-like strings) and only the fields needed for guidance (no agent_sentence, meaning, source row/sheet/workbook,
validation notes). Output is RESTRICTED until approved: registries/linguistic/colloquial_sanitized.jsonl (gitignored) +
a manifest with counts, hash and approval status. Pattern filtering is not proof of de-identification: a human review
of the resource is required before it is marked approved."""
import hashlib, json
from pathlib import Path
from zen.linguistics.colloquial import load
from zen.linguistics.guidance import valid_example

RAW = Path("registries/linguistic/colloquial_register.jsonl")
OUT = Path("registries/linguistic/colloquial_sanitized.jsonl"); MAN = Path("registries/linguistic/colloquial_sanitized.manifest.json")
KEEP = ("entry_id", "language", "source_domain", "functions", "confidence", "formal_phrase", "colloquial", "code_mixed",
        "reason_category", "speaker_role", "issues")
import dataclasses, re
SPLIT = re.compile(r"\s*(?:[;\n]|,\s+|(?:^|\s)\d+[.)]\s+)\s*")


def pieces(e):
    """Rows listing several corrections: split into aligned pairs when formal and spoken phrase counts match
    (deterministic); otherwise the row stays unsplit (and excluded)."""
    f = [x.strip(" .") for x in SPLIT.split(e.formal_phrase) if x and x.strip(" .")]
    c = [x.strip(" .") for x in SPLIT.split(e.colloquial) if x and x.strip(" .")]
    if len(f) > 1 and len(f) == len(c):
        return [dataclasses.replace(e, entry_id=f"{e.entry_id}-p{i + 1}", formal_phrase=a, colloquial=b, code_mixed="",
                                    issues=[x for x in e.issues if x != "multi_phrase_row"] + ["split_from_multi_phrase_row"])
                for i, (a, b) in enumerate(zip(f, c))]
    return [e]


rows, excluded, stats = [], {}, {"rows_split": 0, "pairs_from_split": 0, "full_english_switch_kept": 0}
for e0 in load(RAW):
    ps = pieces(e0) if "multi_phrase_row" in (e0.issues or []) else [e0]
    if len(ps) > 1:
        stats["rows_split"] += 1
    for e in ps:
        if "alternative_fully_latin" in (e.issues or []):     # English said in Latin script is legitimate code-switching
            e = dataclasses.replace(e, issues=[x for x in e.issues if x != "alternative_fully_latin"] + ["full_english_switch"])
        why = valid_example(e, e.language, "agent", allow_full_english=True)
        if why:
            excluded[why] = excluded.get(why, 0) + 1; continue
        stats["pairs_from_split"] += len(ps) > 1
        stats["full_english_switch_kept"] += "full_english_switch" in e.issues
        rows.append({k: getattr(e, k) for k in KEEP})
body = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n"
OUT.write_text(body, encoding="utf-8")
prev = json.loads(MAN.read_text()) if MAN.exists() else {}
sha = hashlib.sha256(body.encode()).hexdigest()
MAN.write_text(json.dumps({"resource": OUT.name, "sha256": sha, "entries": len(rows), "excluded": excluded, "recovery": stats,
                           "fields": KEEP, "approval": prev.get("approval") if prev.get("sha256") == sha else
                           {"status": "pending", "by": None, "date": None, "note": "human review required before external inference"}}, indent=1))
print(len(rows), "entries;", stats, excluded, "; approval:", json.loads(MAN.read_text())["approval"]["status"])
