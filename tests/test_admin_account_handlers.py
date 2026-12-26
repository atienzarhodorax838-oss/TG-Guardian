# 项目由小辞t.me/APL520与Claude共同开发支持二改
from __future__ import annotations

import asyncio
import os
import time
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


def run(coro):
    return asyncio.run(coro)


@pytest.fixture
def env(handler_bot):
    accounts = {
        101: {"+8613800000001": {"runtime_status": "online", "anti_login": True,
                                 "display_phone": "+8613800000001", "session_file": "missing.session"}},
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
        names = ("admin_accounts_list", "admin_storage", "admin_owner", "admin_account_detail",
                 "admin_account_request", "admin_owner_clear_request", "admin_clean_backups_request",
                 "admin_account_cancel", "admin_account_run")
        yield SimpleNamespace(h={n: handler_bot.find(n) for n in names}, audit=audit, safe_edit=safe_edit)


def confirm(env, request_name: str, data: bytes, admin_id: int = 1):
    """Start a request, then run its confirmed action with the issued token."""
    run(env.h[request_name](FakeEvent(admin_id, data)))
    token = aah._pending_account_actions[admin_id]["token"]
    run(env.h["admin_account_run"](FakeEvent(admin_id, f"admin_acc_run_{token}".encode())))


def test_list_shows_every_owner_account(env):
    run(env.h["admin_accounts_list"](FakeEvent(1, b"admin_accounts_0")))
    buttons = env.safe_edit.await_args.kwargs["buttons"]
    callbacks = [b.data.decode() for row in buttons for b in row if b.data and b.data.startswith(b"admin_acc_")]
    assert callbacks == ["admin_acc_101_8613800000001", "admin_acc_102_8613900000002"]


def test_unknown_account_detail_reports_missing(env):
    run(env.h["admin_account_detail"](FakeEvent(1, b"admin_acc_999_1")))
    assert "不存在" in env.safe_edit.await_args.args[1]


def test_kick_requires_confirmation_then_runs_and_audits(env):
    kick = AsyncMock(return_value="✅ 已踢出其他会话（保留当前托管会话）")
    with patch.object(aah.AccountManager, "kick_other_sessions", kick):
        run(env.h["admin_account_request"](FakeEvent(1, b"admin_acc_kick_101_8613800000001")))
        kick.assert_not_awaited()
        assert env.audit.record_attempt.call_args.args[1] == "account.kick_sessions"
        token = aah._pending_account_actions[1]["token"]
        run(env.h["admin_account_run"](FakeEvent(1, f"admin_acc_run_{token}".encode())))
    kick.assert_awaited_once_with(101, "+8613800000001")
    assert env.audit.record_result.call_args.args[1] == "success"


def test_wrong_token_does_nothing(env):
    logout = AsyncMock(return_value="ok")
    with patch.object(aah.AccountManager, "logout_saved_session", logout):
        run(env.h["admin_account_request"](FakeEvent(1, b"admin_acc_logout_102_8613900000002")))
        run(env.h["admin_account_run"](FakeEvent(1, b"admin_acc_run_deadbeef0000")))
    logout.assert_not_awaited()


def test_cancel_clears_pending_and_audits_cancelled(env):
    logout = AsyncMock()
    with patch.object(aah.AccountManager, "logout_saved_session", logout):
        run(env.h["admin_account_request"](FakeEvent(1, b"admin_acc_logout_102_8613900000002")))
        token = aah._pending_account_actions[1]["token"]
        run(env.h["admin_account_cancel"](FakeEvent(1, f"admin_acc_cancel_{token}".encode())))
    logout.assert_not_awaited()
    assert 1 not in aah._pending_account_actions
    assert env.audit.record_result.call_args.args[1] == "cancelled"


def test_expired_confirmation_is_rejected(env):
    kick = AsyncMock()
    with patch.object(aah.AccountManager, "kick_other_sessions", kick):
        run(env.h["admin_account_request"](FakeEvent(1, b"admin_acc_kick_101_8613800000001")))
        aah._pending_account_actions[1]["created_at"] -= aah.PENDING_TTL_SECONDS + 1
        token = aah._pending_account_actions[1]["token"]
        run(env.h["admin_account_run"](FakeEvent(1, f"admin_acc_run_{token}".encode())))
    kick.assert_not_awaited()
    assert env.audit.record_result.call_args.kwargs["error"] == "confirmation_expired"


def test_execution_exception_is_reported_safely(env):
    logout = AsyncMock(side_effect=RuntimeError("boom +8613900000002"))
    with patch.object(aah.AccountManager, "logout_saved_session", logout):
        run(env.h["admin_account_request"](FakeEvent(1, b"admin_acc_logout_102_8613900000002")))
        token = aah._pending_account_actions[1]["token"]
        run(env.h["admin_account_run"](FakeEvent(1, f"admin_acc_run_{token}".encode())))
    assert env.audit.record_result.call_args.args[1] == "failed"
    assert "数据未安全完成变更" in env.safe_edit.await_args.args[1]


def test_delete_local_removes_account_and_reports_success(env):
    from localization import t as localized

    delete = AsyncMock(return_value=localized("zh", "hosting.account_deleted", phone="+8613800000001"))
    with patch.object(aah.AccountManager, "delete_account", delete):
        confirm(env, "admin_account_request", b"admin_acc_delete_101_8613800000001")
    delete.assert_awaited_once_with(101, "+8613800000001")
    assert env.audit.record_result.call_args.args[1] == "success"


def test_storage_summary_splits_active_backup_and_owner(tmp_path):
    (tmp_path / "backup").mkdir()
    (tmp_path / "101_a.session").write_bytes(b"x" * 100)
    (tmp_path / "101_a.session-journal").write_bytes(b"x" * 50)
    (tmp_path / "backup" / "101_a.session.kick.0101-1200.bak").write_bytes(b"x" * 200)
    (tmp_path / "stray.txt").write_bytes(b"x" * 10)
    with patch.object(aah.config, "SESSIONS_DIR", str(tmp_path)):
        summary = aah._storage_summary()
    assert summary["total"] == 360
    assert summary["active"] == 160
    assert summary["backup"] == 200
    assert summary["backup_count"] == 1
    assert summary["owners"] == {101: 350}


def test_clean_backups_removes_only_expired_files(env, tmp_path):
    backup = tmp_path / "backup"
    backup.mkdir()
    old = backup / "101_a.session.kick.old.bak"
    fresh = backup / "101_a.session.kick.new.bak"
    old.write_bytes(b"x" * 10)
    fresh.write_bytes(b"x" * 10)
    past = time.time() - 40 * 86400
    os.utime(old, (past, past))
    with patch.object(aah.config, "SESSIONS_DIR", str(tmp_path)):
        confirm(env, "admin_clean_backups_request", b"admin_clean_backups")
    assert not old.exists()
    assert fresh.exists()
    assert env.audit.record_result.call_args.args[1] == "success"


def test_clear_owner_deletes_every_account_of_the_user(env):
    from localization import t as localized

    delete = AsyncMock(side_effect=lambda owner, phone: localized("zh", "hosting.account_deleted", phone=phone))
    accounts = {101: {
        "+8613800000001": {"display_phone": "+8613800000001"},
        "+8613800000003": {"display_phone": "+8613800000003"},
    }}
    with patch.object(aah.AccountManager, "delete_account", delete), \
         patch.object(aah.asyncio, "sleep", AsyncMock()), \
         patch.object(aah, "user_accounts", accounts):
        confirm(env, "admin_owner_clear_request", b"admin_owner_clear_101")
    assert delete.await_count == 2
    assert env.audit.record_result.call_args.args[1] == "success"
    assert "成功 2 个" in env.safe_edit.await_args.args[1]
