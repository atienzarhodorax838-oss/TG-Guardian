# 项目由小辞t.me/APL520与Claude共同开发支持二改



from __future__ import annotations

import asyncio
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from handlers import admin_handlers
from handlers.handler_utils import clear_state, get_state, set_state


def run(awaitable):
    return asyncio.run(awaitable)


@pytest.fixture(autouse=True)
def _cleanup():
    clear_state(1001)
    admin_handlers._pending_admin_actions.clear()
    yield
    clear_state(1001)
    admin_handlers._pending_admin_actions.clear()


def catalog():
    return {
        "go": {"price": "1", "quota": 2},
        "plus": {"price": "2", "quota": 10, "addon_unit_price": "0.2", "min_addon": 5},
        "pro": {"price": "3", "quota": None},
    }


def periods():
    return {
        30: {"discount_percent": "0"},
        90: {"discount_percent": "5"},
        180: {"discount_percent": "10"},
        365: {"discount_percent": "15"},
    }








def test_display_name_cache_entity_and_failure():
    bot = SimpleNamespace(get_entity=AsyncMock(return_value=SimpleNamespace(first_name="A", last_name="B", username="ab")))
    with patch("handlers.admin_handlers.UserProfileCache.get", return_value=(True, "cached")):
        assert run(admin_handlers._get_user_display_name(bot, 1)) == "cached"
    with patch("handlers.admin_handlers.UserProfileCache.get", return_value=(False, None)), patch(
        "handlers.admin_handlers.UserProfileCache.set_profile"
    ) as save:
        assert run(admin_handlers._get_user_display_name(bot, 1)) == "A B"
    save.assert_called_once()
    bot.get_entity.side_effect = RuntimeError("missing")
    with patch("handlers.admin_handlers.UserProfileCache.get", return_value=(False, None)):
        assert run(admin_handlers._get_user_display_name(bot, 1)) is None




















