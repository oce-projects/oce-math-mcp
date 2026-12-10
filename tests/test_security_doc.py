"""SECURITY.md must say the same as the README about what was tested on Linux."""

from __future__ import annotations

from tests.conftest import ROOT

README = (ROOT / "README.md").read_text(encoding="utf-8")
SECURITY = (ROOT / "SECURITY.md").read_text(encoding="utf-8")


def test_linux_memory_limit_is_reported_as_measured() -> None:
    # The README records a Linux run where /proc/<pid>/limits showed RLIMIT_AS.
    assert "/proc/<pid>/limits" in README
    assert "Linux memory limit and process groups are not tested" not in SECURITY
    lines = [ln for ln in SECURITY.splitlines() if "RLIMIT_AS" in ln and "measured" in ln]
    assert lines, "SECURITY.md should say that RLIMIT_AS was measured on Linux"


def test_process_groups_follow_the_lean_status_on_linux() -> None:
    # Process groups stop Lean on Linux: they are tested only when Lean on Linux is tested.
    lean_untested = "Not tested: Lean on Linux" in README
    group_lines = [ln for ln in SECURITY.splitlines() if "process group" in ln]
    assert group_lines
    if lean_untested:
        assert any("not tested" in ln for ln in group_lines)
