# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import handlers.admin_account_handlers as aah
from handlers.admin_account_handlers import setup_admin_account_handlers


class FakeEvent:
    def __init__(self, sender_id: int, data: bytes):
        self.sender_id = sender_id
        self.data = data
        self.answer = AsyncMock()


@pytest.fixture
def env(handler_bot):
    accounts = {
        101: {"+8613800000001": {"runtime_status": "online", "anti_login": True, "display_phone": "+8613800000001"}},
        102: {"+8613900000002": {"runtime_status": "offline"}},
    }
    audit = MagicMock()
    audit.record_attempt.return_value = "audit-1"
    audit.record_result.return_value = True
    safe_edit = AsyncMock()
    with patch.object(aah, "user_accounts", accounts), \
         patch.object(aah, "AdminAuditLog", audit), \
         patch.object(aah, "safe_edit", safe_edit), \
         patch.object(aah, "require_admin", AsyncMock(return_value=True)), \
         patch.object(aah.DataManager, "get_user_language", return_value="zh"):
        setup_admin_account_handlers(handler_bot)
        handlers = {name: handler_bot.find(name) for name in (
            "admin_accounts_list", "admin_account_detail", "admin_account_request",
            "admin_account_cancel", "admin_account_run")}
        yield SimpleNamespace(handlers=handlers, audit=audit, safe_edit=safe_edit)


def run(coro):
    return asyncio.run(coro)


def test_list_shows_every_owner_account(env):
    event = FakeEvent(1, b"admin_accounts_0")
    run(env.handlers["admin_accounts_list"](event))
    buttons = env.safe_edit.await_args.kwargs["buttons"]
    callbacks = [b.data.decode() for row in buttons for b in row if b.data and b.data.startswith(b"admin_acc_")]
    assert callbacks == ["admin_acc_101_8613800000001", "admin_acc_102_8613900000002"]


def test_unknown_account_detail_reports_missing(env):
    event = FakeEvent(1, b"admin_acc_999_1")
    run(env.handlers["admin_account_detail"](event))
    assert "不存在" in env.safe_edit.await_args.args[1]


def test_kick_requires_confirmation_then_runs_and_audits(env):
    kick = AsyncMock(return_value="✅ 已踢出其他会话（保留当前托管会话）")
    with patch.object(aah.AccountManager, "kick_other_sessions", kick):
        run(env.handlers["admin_account_request"](FakeEvent(1, b"admin_acc_kick_101_8613800000001")))
        kick.assert_not_awaited()
        assert env.audit.record_attempt.call_args.args[1] == "account.kick_sessions"
        token = aah._pending_account_actions[1]["token"]

        run(env.handlers["admin_account_run"](FakeEvent(1, f"admin_acc_run_{token}".encode())))
    kick.assert_awaited_once_with(101, "+8613800000001")
    last = env.audit.record_result.call_args
    assert last.args[1] == "success"
    assert last.kwargs["target_id"] == 101


def test_logout_wrong_token_does_nothing(env):
    logout = AsyncMock(return_value="ok")
    with patch.object(aah.AccountManager, "logout_saved_session", logout):
        run(env.handlers["admin_account_request"](FakeEvent(1, b"admin_acc_logout_102_8613900000002")))
        run(env.handlers["admin_account_run"](FakeEvent(1, b"admin_acc_run_deadbeef0000")))
    logout.assert_not_awaited()


def test_cancel_clears_pending_and_audits_cancelled(env):
    logout = AsyncMock()
    with patch.object(aah.AccountManager, "logout_saved_session", logout):
        run(env.handlers["admin_account_request"](FakeEvent(1, b"admin_acc_logout_102_8613900000002")))
        token = aah._pending_account_actions[1]["token"]
        run(env.handlers["admin_account_cancel"](FakeEvent(1, f"admin_acc_cancel_{token}".encode())))
    logout.assert_not_awaited()
    assert 1 not in aah._pending_account_actions
    assert env.audit.record_result.call_args.args[1] == "cancelled"


def test_expired_confirmation_is_rejected(env):
    kick = AsyncMock()
    with patch.object(aah.AccountManager, "kick_other_sessions", kick):
        run(env.handlers["admin_account_request"](FakeEvent(1, b"admin_acc_kick_101_8613800000001")))
        aah._pending_account_actions[1]["created_at"] -= aah.PENDING_TTL_SECONDS + 1
        token = aah._pending_account_actions[1]["token"]
        run(env.handlers["admin_account_run"](FakeEvent(1, f"admin_acc_run_{token}".encode())))
    kick.assert_not_awaited()
    assert env.audit.record_result.call_args.kwargs["error"] == "confirmation_expired"


def test_execution_exception_is_reported_safely(env):
    logout = AsyncMock(side_effect=RuntimeError("boom +8613900000002"))
    with patch.object(aah.AccountManager, "logout_saved_session", logout):
        run(env.handlers["admin_account_request"](FakeEvent(1, b"admin_acc_logout_102_8613900000002")))
        token = aah._pending_account_actions[1]["token"]
        run(env.handlers["admin_account_run"](FakeEvent(1, f"admin_acc_run_{token}".encode())))
    assert env.audit.record_result.call_args.args[1] == "failed"
    assert "数据未安全完成变更" in env.safe_edit.await_args.args[1]
