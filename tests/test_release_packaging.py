# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




from pathlib import Path
from zipfile import ZipFile

from scripts.build_release import ARCHIVE_COMMENT, build_release


def test_release_archive_uses_runtime_allowlist(tmp_path):
    output = tmp_path / "Anti-Login-v1.0.0.zip"
    build_release(Path(__file__).resolve().parents[1], output)
    with ZipFile(output) as archive:
        names = set(archive.namelist())
        assert archive.comment == ARCHIVE_COMMENT
    assert "LICENSE" in names
    assert "NOTICE" in names
    assert "project_info.py" in names
    assert "tests/test_release_packaging.py" not in names
    assert "requirements-dev.txt" not in names
    assert not any("__pycache__" in name or name.endswith(".session") for name in names)
