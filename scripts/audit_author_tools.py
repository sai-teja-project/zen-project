"""Leakage audit for authoring subagents: list every tool call in a subagent transcript and flag anything other than
reading its own prompt, running `zen sandbox-call`, and writing its own response. Prints tool names/commands only."""
import json, re, sys
for path in sys.argv[1:]:
    bad, ok = [], 0
    for line in open(path):
        try:
            m = json.loads(line).get("message", {})
        except Exception:
            continue
        for c in m.get("content", []) if isinstance(m.get("content"), list) else []:
            if c.get("type") != "tool_use":
                continue
            n, i = c["name"], c.get("input", {})
            target = i.get("file_path") or i.get("command") or i.get("skill") or ""
            allowed = (n == "Read" and target.endswith(".prompt.md")) or (n == "Write" and target.endswith(".response.json")) or n == "SubagentHandback" or \
                      (n == "Bash" and re.match(r"^\s*cat > \S+\.response\.json", target or "")) or \
                      (n == "Bash" and re.match(r"^\s*(cd \S+ && )?\.venv/bin/zen sandbox-call ", target or ""))
            ok += bool(allowed)
            if not allowed:
                bad.append(f"{n}: {str(target)[:120]}")
    print(path.split('/')[-1][:12], "allowed calls:", ok, "| OTHER:", bad or "none")
