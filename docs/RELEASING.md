# Releasing a version

Every version that goes to GitHub follows these steps. The About box of the repository page is
part of the release: it is kept in `docs/github_about.json`, so a test fails when its numbers no
longer match the code.

## Steps

1. Update `VERSION`, `CHANGELOG.md`, `CITATION.cff` and the version badge of `README.md`.
2. Update the documentation that the change touches: `README.md`, `docs/spec/`, `docs/DECISIONS.md`,
   `llms-install.md`, `docs/AGENT_GUIDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `NOTICE` for new data. If the guided projects changed, run
   `tools/docs/projects_page.py`. If the operations changed, run `tools/docs/counts.py` and
   `tools/docs/operations_pages.py`. Write the date and the platform of the tests in "Platform" of the README.
3. Update `docs/github_about.json` (description at most 350 characters, at most 20 topics) and
   keep the `keywords` of `pyproject.toml` among its topics.
4. Write `docs/releases/<version>.md`: a short summary for readers of the release page.
5. Run the four checks of `CONTRIBUTING.md` (ruff check, ruff format, basedpyright, pytest).
6. Commit on `main` and create the annotated tag `v<version>`.
7. Dry run, then publish:

```
python tools/release/publish_github.py
python tools/release/publish_github.py --execute
```

The script pushes `main` and the new `v*` tags (never every tag, never `--force`), sets the
description, homepage and topics, and creates the GitHub Release with the summary followed by
every CHANGELOG section since the last published release, and attaches the wheel and the source package. It needs `gh` logged in with push
rights.

## Announcing

- A published GitHub Release notifies everyone who watches the repository with "All activity"
  or "Custom, Releases". The README tells readers how to do it.
- The release feed is `https://github.com/oce-projects/oce-math-mcp/releases.atom`.
