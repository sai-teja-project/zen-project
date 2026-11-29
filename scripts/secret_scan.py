"""secret-scan/1 (A12, 2026-11-28): refuse an export that contains a credential. Scans the files git would ship (tracked + staged) for
key material and forbidden paths. Prints only file:line and the rule name, never the matched text. Exit 1 on any hit.
Usage: secret_scan.py [repo_dir]"""
import re, subprocess, sys
from pathlib import Path

RULES = {
    "private_key_block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "gcp_service_account": re.compile(r'"type"\s*:\s*"service_account"|"private_key_id"\s*:'),
    "google_api_key": re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    "anthropic_or_openai_key": re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_\-]{24,}"),
    "mongodb_uri_with_password": re.compile(r"mongodb(?:\+srv)?://[^\s:@/]+:[^\s@/]+@"),
    "bearer_token": re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._\-]{20,}"),
}
PATHS = re.compile(r"(^|/)(hydo?gen[^/]*\.json|zen_private_prod/.*|keys/.+|[^/]*\.mongo\.env|[^/]*\.litellm\.env|(?!\.env\.example$)[^/]*\.env)$", re.I)


def main(root="."):
    root = Path(root)
    if (root / ".git").exists():
        files = subprocess.run(["git", "-C", str(root), "ls-files", "-c", "--others", "--exclude-standard"], capture_output=True, text=True, check=True).stdout.split("\n")
        files = [f for f in files if f]
    else:   # a staging directory (sync-github/2): every file in it ships
        files = [str(p.relative_to(root)) for p in sorted(root.rglob("*")) if p.is_file() or p.is_symlink()]
    hits = []
    for f in files:
        if PATHS.search(f):
            hits.append(f"{f}: forbidden_path"); continue
        p = root / f
        try:
            if p.stat().st_size > 20_000_000: continue
            txt = p.read_text(errors="ignore")
        except (OSError, UnicodeDecodeError):
            continue
        for i, line in enumerate(txt.splitlines(), 1):
            for name, rx in RULES.items():
                if rx.search(line): hits.append(f"{f}:{i}: {name}")
    for h in hits: print(h)
    print(f"secret-scan/2: {len(files)} files, {len(hits)} hits")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
