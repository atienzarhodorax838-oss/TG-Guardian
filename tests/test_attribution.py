# 项目由小辞t.me/APL520与Claude共同开发支持二改



from pathlib import Path

from project_info import PROJECT_ATTRIBUTION, PROJECT_AUTHOR, PROJECT_HANDLE


ROOT = Path(__file__).resolve().parents[1]
COPYRIGHT = "Copyright (c) 2026 小辞 (@APL313)"
SPDX = "SPDX-License-Identifier: MIT"


def test_project_license_and_attribution_files():
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License")
    assert COPYRIGHT in license_text
    assert PROJECT_AUTHOR in notice and PROJECT_HANDLE in notice
    assert PROJECT_ATTRIBUTION in readme


def test_tracked_python_files_have_no_comment_headers():
    excluded_parts = {".git", "dist", "__pycache__", ".pytest_cache"}
    files = [
        path for path in ROOT.rglob("*.py")
        if not excluded_parts.intersection(path.relative_to(ROOT).parts)
    ]
    assert files
    remaining = []
    for path in files:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:5])
        if COPYRIGHT in head or SPDX in head:
            remaining.append(str(path.relative_to(ROOT)))
    assert not remaining
