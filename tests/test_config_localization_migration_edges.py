# 项目由小辞t.me/APL520与Claude共同开发支持二改



from __future__ import annotations

import ast
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

import localization
import migrate_runtime_data
import settings


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_localization_catalog_validation_and_fallbacks():
    assert localization._fields("hello {user.name} {items[0]}") == {"user", "items"}
    localization.validate_catalogs()
    with patch.object(localization, "EN", {**localization.EN, "extra": "x"}):
        with pytest.raises(RuntimeError, match="locale key mismatch"):
            localization.validate_catalogs()
    changed = dict(localization.EN)
    key = next(iter(changed))
    changed[key] = changed[key] + " {different}"
    with patch.object(localization, "EN", changed):
        with pytest.raises(RuntimeError, match="placeholder mismatch"):
            localization.validate_catalogs()
    assert localization.t("unsupported", "common.back") == localization.t("zh", "common.back")
    with pytest.raises(KeyError, match="unknown localization key"):
        localization.t("en", "missing.key")
    assert localization.localized_result("zh", "验证码已发送") == "验证码已发送"
    assert "Login code" in localization.localized_result("en", "验证码已发送")
    assert localization.localized_result("en", "未匹配中文") == "The operation finished."






