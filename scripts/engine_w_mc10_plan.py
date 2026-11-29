"""Render the frozen Engine W mc10 plan (experiments/engine_w_mc10/plan.yaml + target_specs.yaml) into the per-call design
document from the approved package metadata. No model calls. Usage: engine_w_mc10_plan.py <out.md>"""
import sys
from pathlib import Path
import yaml
from zen.registries.domain import load_scenarios
REPO = Path(__file__).resolve().parents[1]; D = REPO / "experiments/engine_w_mc10"
plan = yaml.safe_load((D / "plan.yaml").read_text()); spec = yaml.safe_load((D / "target_specs.yaml").read_text())
A = load_scenarios("automotive"); L = []
w = L.append
w("# Engine W: ten multi-compositional Hindi automotive call designs (engine-w-mc10/1)\n")
w("Frozen before generation. Rendered from the approved package metadata; situations (names, values) are synthesised in the paid run. "
  "The author knows the targets; the candidate never does.\n")
for c in plan["calls"]:
    s = A[c["package"]]
    st = s.initial_state or {}
    recs = [k for k in st if k != "context" and st[k]]
    w(f"\n## Call {c['slot'] + 1}: {s.title}\n")
    w(f"- **Package:** `{s.id}` ({s.direction}; composite {s.composite or (s.composition or {}).get('id') if isinstance(s.composition, dict) else s.composite})")
    w(f"- **1. Primary customer objective:** {s.customer_objective}" + (f"; also: {', '.join(s.secondary_objectives)}" if s.secondary_objectives else ""))
    w(f"- **2. Initial business state:** records {', '.join(recs)}; context date {st.get('context', {}).get('now', '?')}")
    w(f"- **3. Linked atomic scenarios:** {', '.join(s.catalog_scenarios)} (use cases {', '.join(s.use_cases)})")
    tr = s.state_transitions or []
    w(f"- **4. Conditional transitions:** " + ("; ".join(str(t)[:160] for t in tr) if tr else "workflow order: " + " → ".join(x[:70] for x in s.workflow)))
    cs = (s.condition_space.model_dump() if s.condition_space else {}).get("customer", {}) or {}
    w(f"- **5. Customer constraints and alternatives:** reasons: {'; '.join(s.customer_reasons or [])}. Variation: " +
      ", ".join(f"{k} ∈ {sorted(set(map(str, v)))}" for k, v in cs.items()))
    w(f"- **6. Tools and policies:** tools {', '.join(s.tools)}; policies " + "; ".join(f"{getattr(p,'id',None) or p['id']}: {(getattr(p,'text',None) or p['text'])[:110]}" for p in s.policies))
    w(f"- **7. Intended capabilities:** primary `{c['primary']}`, secondary `{c['secondary']}`")
    w(f"- **8. Possible terminal outcomes:** {', '.join(s.terminal_states)} (natural outcome preserved; no forced completion)")
w("\n## Target specifications\n")
for k in sorted({x for c in plan['calls'] for x in (c['primary'], c['secondary'])}):
    v = spec[k]; w(f"\n### {k}: {v['capability']}\n")
    for f in ("conditions", "decision_boundary", "stimulus", "evidence", "acceptable", "failures_for_mutation", "tools"):
        w(f"- **{f.replace('_', ' ')}:** {v[f]}")
Path(sys.argv[1]).write_text("\n".join(L) + "\n"); print("written", sys.argv[1])
