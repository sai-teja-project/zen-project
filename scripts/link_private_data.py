"""test-env/1 (owner 2026-11-30): link the private, gitignored data into a checkout or worktree, the way the main checkout has it.
Private files live outside the repo, mirroring repo paths, in two places (mode 700/600):
  ~/zen_private_prod/repo_local/  production-derived aggregates and fixtures (indexed by the privacy guard, prod-index/1)
  ~/zen_private_data/repo_local/  private non-production data: the owner's workbooks, metadata proposals, colloquial registers,
                                  the sandbox signing key (kept OUT of zen_private_prod so the send-time guard does not treat it
                                  as production text). A path is linked where the repo has no
file of that name: a directory the repo lacks is linked whole (tests/fixtures/integrity), a directory the repo has is entered.
Nothing is copied and nothing is printed except the relative paths linked. Usage: link_private_data.py [checkout_dir]"""
import os, sys
from pathlib import Path

SOURCES = [Path.home() / "zen_private_prod/repo_local", Path.home() / "zen_private_data/repo_local"]


def link(src: Path, dst: Path, rel: str = "") -> list[str]:
    out = []
    for p in sorted(src.iterdir()):
        d = dst / p.name; r = f"{rel}{p.name}"
        if d.is_symlink() or (d.exists() and not p.is_dir()):
            continue                                            # already present (linked, or a real file of the same name)
        if p.is_dir() and d.is_dir():
            out += link(p, d, r + "/")
        elif not d.exists():
            d.parent.mkdir(parents=True, exist_ok=True); os.symlink(p, d); out.append(r)
    return out


def missing(root: Path) -> list[str]:
    """private paths the checkout cannot see (for the pytest header)."""
    out = []
    def walk(src: Path, dst: Path, rel: str = ""):
        for p in sorted(src.iterdir()):
            d = dst / p.name
            if p.is_dir() and d.is_dir() and not d.is_symlink(): walk(p, d, f"{rel}{p.name}/")
            elif not d.exists(): out.append(f"{rel}{p.name}")
    for src in SOURCES:
        if src.is_dir(): walk(src, root)
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]).resolve()
    done = [r for src in SOURCES if src.is_dir() for r in link(src, root)]
    if not any(src.is_dir() for src in SOURCES): sys.exit("no private data found")
    print(f"linked {len(done)}: " + ", ".join(done) if done else "nothing to link (all present)")
