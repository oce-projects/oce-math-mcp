"""Publish a release of oce-math-mcp on GitHub: push main and the new tags, update the About box
and the topics, create the GitHub Release.

Version 1.1.0 (2027-01-02). Changelog: 1.1.0 wheel and source attached to the Release; 1.0.0 first version.

The About box (description, homepage, topics) lives in `docs/github_about.json`, so it is reviewed
and tested like the code (`tests/test_release_publish.py`) and never forgotten. The release notes
are `docs/releases/<version>.md` followed by every CHANGELOG section newer than the last published
release.

Needs `uv`, `git` and `gh` (logged in with push rights). By default it only prints what it would do:

    python tools/release/publish_github.py               # dry run
    python tools/release/publish_github.py --execute     # do it

Options: --version (default: the VERSION file), --since (default: the latest release on GitHub),
--repo (default: oce-projects/oce-math-mcp), --remote (default: origin).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "oce-projects/oce-math-mcp"
TOPIC = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")
GIT = ["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]


def vtuple(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.lstrip("v").split("."))


def load_about(path: Path) -> dict:
    """Read and check the About box: GitHub allows 350 characters and 20 topics."""
    about = json.loads(path.read_text(encoding="utf-8"))
    desc, topics = about["description"], about["topics"]
    if not 0 < len(desc) <= 350:
        raise ValueError(f"description: {len(desc)} characters, GitHub allows 1 to 350")
    if len(topics) > 20 or len(set(topics)) != len(topics):
        raise ValueError("topics: at most 20, no repeats")
    bad = [t for t in topics if not TOPIC.match(t)]
    if bad:
        raise ValueError(f"topics not valid on GitHub (lowercase, digits, hyphens, 50 max): {bad}")
    return about


def changelog_sections(text: str, since: str, upto: str) -> str:
    """The CHANGELOG sections with since < version <= upto, newest first, as in the file."""
    parts = re.split(r"(?m)^(?=## \d+\.\d+\.\d+)", text)
    keep = []
    for part in parts:
        m = re.match(r"## (\d+\.\d+\.\d+)", part)
        if m and vtuple(since) < vtuple(m.group(1)) <= vtuple(upto):
            keep.append(part.rstrip() + "\n")
    return "\n".join(keep)


def release_notes(root: Path, version: str, since: str) -> str:
    intro = root / "docs" / "releases" / f"{version}.md"
    head = intro.read_text(encoding="utf-8").rstrip() + "\n\n" if intro.exists() else ""
    body = changelog_sections((root / "CHANGELOG.md").read_text(encoding="utf-8"), since, version)
    if not body:
        raise ValueError(f"no CHANGELOG section between {since} and {version}")
    return head + "## Changes\n\n" + re.sub(r"(?m)^## ", "### ", body)


def tags_to_push(all_tags: list[str], since: str, version: str) -> list[str]:
    tags = [t for t in all_tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    return sorted((t for t in tags if vtuple(since) < vtuple(t) <= vtuple(version)), key=vtuple)


def plan(
    version: str,
    since: str,
    tags: list[str],
    about: dict,
    repo: str,
    remote: str,
    notes_file: str,
    assets: tuple[str, ...] = (),
) -> list[list[str]]:
    """The commands, in order. Topics are replaced as a whole set; `assets` are attached to the Release."""
    cmds = [[*GIT, "push", remote, "main"]]
    if tags:
        cmds.append([*GIT, "push", remote, *tags])
    cmds.append(
        [
            "gh",
            "repo",
            "edit",
            repo,
            "--description",
            about["description"],
            "--homepage",
            about.get("homepage", ""),
        ]
    )
    cmds.append(
        ["gh", "api", "-X", "PUT", f"repos/{repo}/topics", "--input", "-"]
    )  # stdin: {"names": [...]}
    cmds.append(["gh", "release", "create", f"v{version}", "--repo", repo, "--title", f"oce-math-mcp {version}",
                 "--notes-file", notes_file, "--verify-tag", "--latest", *assets])  # fmt: skip
    return cmds


def _out(cmd: list[str]) -> str:
    return subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()  # noqa: S603 - fixed argv lists, no shell


def build(version: str, folder: Path) -> tuple[str, ...]:
    """The package of the release, wheel and source, built before anything is pushed."""
    _out(["uv", "build", "--out-dir", str(folder)])
    found = tuple(sorted(str(f) for f in folder.iterdir() if f.suffix in (".whl", ".gz")))
    if len(found) != 2 or not all(version in Path(f).name for f in found):
        raise ValueError(f"wheel and source of {version} expected, found {found}")
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--version", default=(ROOT / "VERSION").read_text().strip())
    ap.add_argument("--since", default=None, help="last version already released on GitHub")
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--execute", action="store_true", help="run the commands (default: print them)")
    a = ap.parse_args(argv)

    if _out(["git", "status", "--porcelain"]):
        print("Stop: the working tree has uncommitted changes.")
        return 2
    if _out(["git", "branch", "--show-current"]) != "main":
        print("Stop: not on main.")
        return 2
    tag = f"v{a.version}"
    if _out(["git", "rev-list", "-n", "1", tag]) != _out(["git", "rev-parse", "HEAD"]):
        print(f"Stop: tag {tag} is missing or is not on HEAD.")
        return 2
    since = a.since or _out(
        ["gh", "release", "view", "--repo", a.repo, "--json", "tagName", "-q", ".tagName"]
    ).lstrip("v")
    about = load_about(ROOT / "docs" / "github_about.json")
    tags = tags_to_push(_out(["git", "tag"]).split(), since, a.version)
    notes = release_notes(ROOT, a.version, since)
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
        fh.write(notes)
    assets = build(a.version, Path(tempfile.mkdtemp())) if a.execute else ("<wheel>", "<sdist>")
    cmds = plan(a.version, since, tags, about, a.repo, a.remote, fh.name, assets)
    print(
        f"Release {a.version}, last on GitHub {since}; {len(tags)} tags; notes {len(notes)} characters in {fh.name}"
    )
    for c in cmds:
        shown = ["git", *c[len(GIT) :]] if c[: len(GIT)] == GIT else c
        print(("RUN  " if a.execute else "PLAN ") + " ".join(shown))
        if a.execute:
            stdin = json.dumps({"names": about["topics"]}) if c[:2] == ["gh", "api"] else None
            r = subprocess.run(c, cwd=ROOT, input=stdin, text=True, capture_output=True)  # noqa: S603 - fixed argv lists, no shell
            if r.returncode:
                print(r.stdout + r.stderr)
                return r.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
