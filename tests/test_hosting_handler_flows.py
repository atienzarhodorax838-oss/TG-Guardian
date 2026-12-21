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
from unittest.mock import AsyncMock, Mock, patch

import pytest

from handlers import hosting_handlers
from handlers.handler_utils import clear_state, get_state, set_state


def run(awaitable):
    return asyncio.run(awaitable)


def register(handler_bot):
    run(hosting_handlers.setup_hosting_handlers(handler_bot))
    return handler_bot


class PatternMatch:
    def __init__(self, *groups):
        self.groups = groups

    def group(self, index):
        return self.groups[index - 1]


def test_hosting_menu_denied_empty_and_paginated(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_menu")
    denied = event_factory(data=b"hosting_menu")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=False):
        run(callback(denied))
    denied.answer.assert_awaited_once()

    empty = event_factory(data=b"hosting_menu")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value={}
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(callback(empty))
    assert edit.await_args.kwargs["buttons"][0][0].data == b"back_to_main"

    accounts = {
        f"+{100000 + index}": {"display_phone": f"phone-{index}"}
        for index in range(30)
    }
    page = event_factory(data=b"hosting_menu_1")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value=accounts
    ), patch(
        "handlers.hosting_handlers.AccountManager.get_compact_hosting_status_text",
        return_value="online",
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(callback(page))
    buttons = edit.await_args.kwargs["buttons"]
    assert any(button.data == b"hosting_menu_0" for row in buttons for button in row)
    assert buttons[-1][0].data == b"back_to_main"


def test_hosting_select_invalid_denied_missing_and_success(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_select_account")
    invalid = event_factory(data=b"bad")
    run(callback(invalid))
    invalid.answer.assert_awaited_once_with()
    denied = event_factory(data=b"hosting_sel_123")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=False):
        run(callback(denied))
    missing = event_factory(data=b"hosting_sel_123")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value={}
    ):
        run(callback(missing))
    success = event_factory(data=b"hosting_sel_123")
    accounts = {"+123": {"display_phone": "+1 23"}}
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value=accounts
    ), patch(
        "handlers.hosting_handlers.AccountManager.get_hosting_status_text", return_value="ready"
    ), patch("handlers.hosting_handlers.hosting_account_buttons", return_value=[]), patch(
        "handlers.hosting_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(callback(success))
    assert "+1 23" in edit.await_args.args[1]


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("hosting_kick", b"bad"),
        ("hosting_kick_confirm", b"bad"),
        ("hosting_code", b"bad"),
        ("hosting_code_exit", b"bad"),
    ],
)
def test_hosting_regex_callbacks_ignore_invalid_data(handler_bot, event_factory, name, data):
    register(handler_bot)
    event = event_factory(data=data)
    run(handler_bot.find(name)(event))
    event.answer.assert_awaited_once_with()


def test_hosting_kick_confirm_code_and_exit_flows(handler_bot, event_factory):
    register(handler_bot)
    with patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_kick")(event_factory(data=b"hosting_kick_123")))
    assert b"hosting_kick_confirm_123" in [
        button.data for row in edit.await_args.kwargs["buttons"] for button in row
    ]

    with patch(
        "handlers.hosting_handlers.AccountManager.kick_other_sessions",
        new=AsyncMock(return_value="done"),
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(
            handler_bot.find("hosting_kick_confirm")(
                event_factory(data=b"hosting_kick_confirm_123")
            )
        )
    assert "done" in edit.await_args.args[1]

    for result in ("active", "❌ failed"):
        with patch(
            "handlers.hosting_handlers.AccountManager.start_code_fetch",
            new=AsyncMock(return_value=result),
        ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
            run(handler_bot.find("hosting_code")(event_factory(data=b"hosting_code_123")))
        assert "+123" in edit.await_args.args[1]

    with patch(
        "handlers.hosting_handlers.AccountManager.stop_code_fetch",
        new=AsyncMock(return_value="stopped"),
    ), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts",
        return_value={"+123": {"display_phone": "shown"}},
    ), patch(
        "handlers.hosting_handlers.AccountManager.get_hosting_status_text",
        return_value="status",
    ), patch("handlers.hosting_handlers.hosting_account_buttons", return_value=[]), patch(
        "handlers.hosting_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(handler_bot.find("hosting_code_exit")(event_factory(data=b"hosting_code_exit_123")))
    assert "stopped" in edit.await_args.args[1]


@pytest.mark.parametrize("case", ["denied", "missing", "offline", "young", "success"])
def test_hosting_clean_menu_guards_and_success(handler_bot, event_factory, case):
    register(handler_bot)
    event = event_factory(pattern_match=PatternMatch(b"123"))
    access = case != "denied"
    accounts = {} if case == "missing" else {"+123": {"display_phone": "shown"}}
    online = case != "offline"
    remaining = 30 if case == "young" else 0
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=access), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value=accounts
    ), patch("handlers.hosting_handlers.AccountManager.is_account_online", return_value=online), patch(
        "handlers.hosting_handlers.AccountManager.get_hosting_clean_remaining_seconds",
        return_value=remaining,
    ), patch(
        "handlers.hosting_handlers.AccountManager.hosting_clean_age_message", return_value="wait"
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_clean_menu")(event))
    if case == "success":
        edit.assert_awaited_once()
    else:
        edit.assert_not_awaited()
        event.answer.assert_awaited_once()


def test_hosting_clean_pick_and_confirm(handler_bot, event_factory):
    register(handler_bot)
    pick = event_factory(pattern_match=PatternMatch(b"all", b"123"))
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts",
        return_value={"+123": {"display_phone": "shown"}},
    ), patch(
        "handlers.hosting_handlers.AccountManager.get_hosting_clean_remaining_seconds",
        return_value=0,
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_clean_pick")(pick))
    assert "shown" in edit.await_args.args[1]
    assert b"hosting_clean_confirm_all_123" in [
        button.data for row in edit.await_args.kwargs["buttons"] for button in row
    ]

    result = SimpleNamespace(
        status="success",
        chats_deleted=1,
        contacts_deleted=1,
        errors=[],
    )
    confirm = event_factory(pattern_match=PatternMatch(b"all", b"123"))
    with patch(
        "handlers.hosting_handlers.AccountManager.clean_hosted_account",
        new=AsyncMock(return_value=result),
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_clean_confirm")(confirm))
    assert edit.await_count == 2
    assert "删除对话" in edit.await_args_list[-1].args[1]


@pytest.mark.parametrize("case", ["invalid", "denied", "missing", "success"])
def test_hosting_2fa_menu_paths(handler_bot, event_factory, case):
    register(handler_bot)
    data = b"bad" if case == "invalid" else b"hosting_2fa_123"
    event = event_factory(data=data)
    with patch(
        "handlers.hosting_handlers.AccountManager.check_access", return_value=case != "denied"
    ), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts",
        return_value={} if case == "missing" else {"+123": {"display_phone": "shown"}},
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_2fa_menu")(event))
    if case == "success":
        edit.assert_awaited_once()
    elif case == "invalid":
        event.answer.assert_not_awaited()
    else:
        event.answer.assert_awaited_once()


def test_hosting_2fa_reset_change_and_set_prompts(handler_bot, event_factory):
    register(handler_bot)
    with patch(
        "handlers.hosting_handlers.AccountManager.request_2fa_reset",
        new=AsyncMock(return_value="requested"),
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(
            handler_bot.find("hosting_reset_password")(
                event_factory(data=b"hosting_2fa_reset_123")
            )
        )
    assert "requested" in edit.await_args.args[1]

    for name, data, action in (
        ("hosting_2fa_change", b"hosting_2fa_change_123", "change"),
        ("hosting_2fa_set", b"hosting_2fa_set_123", "set"),
    ):
        clear_state(1)
        with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
            "handlers.hosting_handlers.time.time", return_value=100
        ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()):
            run(handler_bot.find(name)(event_factory(sender_id=1, data=data)))
        assert get_state(1)["hosting_2fa_action"] == action


def test_hosting_2fa_text_input_ignores_commands_and_inactive_state(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_2fa_text_input")
    command = event_factory(sender_id=1, text="/cancel")
    run(callback(command))
    command.respond.assert_not_awaited()
    plain = event_factory(sender_id=2, text="password")
    run(callback(plain))
    plain.respond.assert_not_awaited()


def test_hosting_2fa_text_input_expired_and_invalid_state(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_2fa_text_input")
    set_state(1, waiting_hosting_2fa_input=True, hosting_2fa_action="bad")
    invalid = event_factory(sender_id=1, text="password")
    run(callback(invalid))
    invalid.delete.assert_awaited_once()
    assert get_state(1) == {}
    set_state(
        2,
        waiting_hosting_2fa_input=True,
        hosting_2fa_action="set",
        hosting_2fa_phone="+123",
        hosting_2fa_created_at=1,
    )
    expired = event_factory(sender_id=2, text="password")
    with patch("handlers.hosting_handlers.time.time", return_value=1000):
        run(callback(expired))
    expired.delete.assert_awaited_once()
    assert get_state(2) == {}


def test_hosting_2fa_text_input_retries_and_operations(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_2fa_text_input")
    base = {
        "waiting_hosting_2fa_input": True,
        "hosting_2fa_phone": "+123",
        "hosting_2fa_created_at": 100,
        "hosting_2fa_attempts": 0,
    }
    set_state(1, **base, hosting_2fa_action="change")
    invalid = event_factory(sender_id=1, text="one")
    with patch("handlers.hosting_handlers.time.time", return_value=100):
        run(callback(invalid))
    invalid.delete.assert_awaited_once()
    assert get_state(1)["hosting_2fa_attempts"] == 1

    set_state(2, **base, hosting_2fa_action="set")
    empty = event_factory(sender_id=2, text="")
    with patch("handlers.hosting_handlers.time.time", return_value=100):
        run(callback(empty))
    assert get_state(2)["hosting_2fa_attempts"] == 1

    set_state(3, **base, hosting_2fa_action="change")
    wrong = event_factory(sender_id=3, text="old new")
    with patch("handlers.hosting_handlers.time.time", return_value=100), patch(
        "handlers.hosting_handlers.AccountManager.change_hosted_2fa",
        new=AsyncMock(return_value="旧二级密码错误"),
    ):
        run(callback(wrong))
    assert get_state(3)["hosting_2fa_attempts"] == 1

    set_state(4, **base, hosting_2fa_action="change")
    clear = event_factory(sender_id=4, text="old clear")
    with patch("handlers.hosting_handlers.time.time", return_value=100), patch(
        "handlers.hosting_handlers.AccountManager.clear_hosted_2fa",
        new=AsyncMock(return_value="cleared"),
    ) as operation:
        run(callback(clear))
    operation.assert_awaited_once_with(4, "+123", "old")
    assert get_state(4) == {}

    set_state(5, **base, hosting_2fa_action="set")
    success = event_factory(sender_id=5, text="new-password")
    with patch("handlers.hosting_handlers.time.time", return_value=100), patch(
        "handlers.hosting_handlers.AccountManager.set_hosted_2fa",
        new=AsyncMock(return_value="set"),
    ) as operation:
        run(callback(success))
    operation.assert_awaited_once_with(5, "+123", "new-password")
    assert get_state(5) == {}


def test_hosting_kick_all_confirm_and_run(handler_bot, event_factory):
    register(handler_bot)
    accounts = {"+1": {"display_phone": "+1"}, "+2": {"display_phone": "+2"}}
    patches = (
        patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True),
        patch("handlers.hosting_handlers.AccountManager.get_user_accounts", return_value=accounts),
    )
    with patches[0], patches[1], patch(
        "handlers.hosting_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(handler_bot.find("hosting_kick_all")(event_factory(data=b"hosting_killall")))
    assert b"hosting_killall_ok" in [
        button.data for row in edit.await_args.kwargs["buttons"] for button in row
    ]

    outcome = {
        "ok": True,
        "message": "",
        "results": [
            {"phone": "+1", "display_phone": "+1", "ok": True, "message": "done"},
            {"phone": "+2", "display_phone": "+2", "ok": False, "message": "wait"},
        ],
    }
    with patches[0], patches[1], patch(
        "handlers.hosting_handlers.AccountManager.kick_all_other_sessions",
        new=AsyncMock(return_value=outcome),
    ) as kick, patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_kick_all_confirm")(event_factory(data=b"hosting_killall_ok")))
    kick.assert_awaited_once()
    assert "+2" in edit.await_args.args[1]
    assert not hosting_handlers._KICK_ALL_RUNNING


def test_hosting_kick_all_rejects_concurrent_run(handler_bot, event_factory):
    register(handler_bot)
    event = event_factory(data=b"hosting_killall_ok")
    hosting_handlers._KICK_ALL_RUNNING.add(event.sender_id)
    try:
        with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
            "handlers.hosting_handlers.AccountManager.get_user_accounts",
            return_value={"+1": {}},
        ), patch(
            "handlers.hosting_handlers.AccountManager.kick_all_other_sessions",
            new=AsyncMock(),
        ) as kick:
            run(handler_bot.find("hosting_kick_all_confirm")(event))
        kick.assert_not_awaited()
        assert event.answer.await_args.kwargs.get("alert") is True
    finally:
        hosting_handlers._KICK_ALL_RUNNING.discard(event.sender_id)


def test_hosting_logout_asks_for_confirmation(handler_bot, event_factory):
    register(handler_bot)
    accounts = {"+123": {"display_phone": "+1 23"}}
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value=accounts
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(handler_bot.find("hosting_logout")(event_factory(data=b"hosting_logout_123")))
    assert "+1 23" in edit.await_args.args[1]
    buttons = [button.data for row in edit.await_args.kwargs["buttons"] for button in row]
    assert b"hosting_logout_confirm_123" in buttons
    assert b"hosting_sel_123" in buttons


def test_hosting_logout_rejects_denied_missing_and_invalid(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_logout")
    invalid = event_factory(data=b"hosting_logout_abc")
    run(callback(invalid))
    invalid.answer.assert_awaited_once_with()

    denied = event_factory(data=b"hosting_logout_123")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=False):
        run(callback(denied))
    assert denied.answer.await_args.kwargs.get("alert") is True

    missing = event_factory(data=b"hosting_logout_123")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.get_user_accounts", return_value={}
    ):
        run(callback(missing))
    assert missing.answer.await_args.kwargs.get("alert") is True


def test_hosting_logout_confirm_runs_logout_and_reports_result(handler_bot, event_factory):
    register(handler_bot)
    callback = handler_bot.find("hosting_logout_confirm")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.logout_saved_session",
        new=AsyncMock(return_value="done"),
    ) as logout, patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(callback(event_factory(data=b"hosting_logout_confirm_123")))
    logout.assert_awaited_once_with(1001, "+123")
    assert "done" in edit.await_args.args[1]
    assert edit.await_args.kwargs["buttons"][0][0].data == b"hosting_menu"

    failing = event_factory(data=b"hosting_logout_confirm_123")
    with patch("handlers.hosting_handlers.AccountManager.check_access", return_value=True), patch(
        "handlers.hosting_handlers.AccountManager.logout_saved_session",
        new=AsyncMock(side_effect=RuntimeError("boom")),
    ), patch("handlers.hosting_handlers.safe_edit", new=AsyncMock()) as edit:
        run(callback(failing))
    assert "boom" in edit.await_args.args[1]


def test_logout_saved_session_deletes_telegram_account_before_local_cleanup(monkeypatch):
    from accounts.account_manager import AccountManager
    from localization import t
    from storage.data_manager import DataManager

    order = []
    client = AsyncMock(side_effect=lambda request: order.append("telegram"))
    ensure = AsyncMock(return_value=(True, {}, "+123", {}, client, ""))
    delete = AsyncMock(side_effect=lambda *_: order.append("local") or t("zh", "hosting.account_deleted", phone="+1 23"))
    monkeypatch.setattr(DataManager, "get_user_language", staticmethod(lambda user_id: "zh"))
    monkeypatch.setattr(AccountManager, "check_access", staticmethod(lambda user_id: True))
    monkeypatch.setattr(AccountManager, "get_user_accounts", staticmethod(lambda user_id: {"+123": {"display_phone": "+1 23"}}))
    monkeypatch.setattr(AccountManager, "ensure_hosted_client_ready", staticmethod(ensure))
    monkeypatch.setattr(AccountManager, "delete_account", staticmethod(delete))

    result = asyncio.run(AccountManager.logout_saved_session(1001, "+123"))
    client.assert_awaited_once()
    assert order == ["telegram", "local"]
    delete.assert_awaited_once_with(1001, "+123")
    assert result == t("zh", "hosting.logout_done", phone="+1 23")


def test_logout_saved_session_keeps_local_state_when_telegram_refuses(monkeypatch):
    from accounts.account_manager import AccountManager
    from storage.data_manager import DataManager

    client = AsyncMock(side_effect=RuntimeError("refused"))
    ensure = AsyncMock(return_value=(True, {}, "+123", {}, client, ""))
    handle = AsyncMock(return_value="remote-error")
    delete = AsyncMock()
    monkeypatch.setattr(DataManager, "get_user_language", staticmethod(lambda user_id: "zh"))
    monkeypatch.setattr(AccountManager, "check_access", staticmethod(lambda user_id: True))
    monkeypatch.setattr(AccountManager, "get_user_accounts", staticmethod(lambda user_id: {"+123": {"display_phone": "+1 23"}}))
    monkeypatch.setattr(AccountManager, "ensure_hosted_client_ready", staticmethod(ensure))
    monkeypatch.setattr(AccountManager, "handle_hosted_operation_error", staticmethod(handle))
    monkeypatch.setattr(AccountManager, "delete_account", staticmethod(delete))

    result = asyncio.run(AccountManager.logout_saved_session(1001, "+123"))
    assert result == "remote-error"
    handle.assert_awaited_once()
    delete.assert_not_awaited()


def test_logout_saved_session_passes_through_failures(monkeypatch):
    from accounts.account_manager import AccountManager
    from localization import t
    from storage.data_manager import DataManager

    monkeypatch.setattr(DataManager, "get_user_language", staticmethod(lambda user_id: "zh"))
    monkeypatch.setattr(AccountManager, "check_access", staticmethod(lambda user_id: False))
    assert asyncio.run(AccountManager.logout_saved_session(1001, "+123")) == t("zh", "hosting.no_access")

    monkeypatch.setattr(AccountManager, "check_access", staticmethod(lambda user_id: True))
    monkeypatch.setattr(AccountManager, "get_user_accounts", staticmethod(lambda user_id: {}))
    assert asyncio.run(AccountManager.logout_saved_session(1001, "+123")) == t(
        "zh", "protection.no_account"
    )
