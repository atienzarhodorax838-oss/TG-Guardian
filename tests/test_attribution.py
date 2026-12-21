# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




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
