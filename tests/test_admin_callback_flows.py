# 项目由小辞t.me/APL520与Claude共同开发支持二改



from __future__ import annotations

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from handlers import admin_handlers
from handlers.handler_utils import clear_state, set_state


def run(awaitable):
    return asyncio.run(awaitable)


def payment_stub(**overrides):
    order = {
        "order_id": "o1",
        "user_id": 2,
        "status": "pending",
        "processed": False,
        "amount": "1",
        "coin": "USDT",
        "type": "subscription",
        "plan_id": "go",
        "period_days": 30,
        "created_time": 1,
    }
    values = {
        "pending_orders": {"o1": order},
        "get_admin_report": Mock(return_value={"amounts": {"USDT": "1"}, "new_paid_users": 1, "start_time": 1, "end_time": 2}),
        "list_admin_orders": Mock(return_value={"items": [order], "total": 1, "page": 0, "max_page": 0}),
        "get_order_snapshot": Mock(return_value=order),
        "get_order_retry_snapshot": Mock(return_value=None),
        "check_order_status": AsyncMock(return_value={"success": True}),
        "process_paid_order": AsyncMock(return_value=True),
        "cancel_order": AsyncMock(return_value={"success": True}),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def register(handler_bot, payment=None):
    payment = payment or payment_stub()
    run(admin_handlers.setup_admin_handlers(handler_bot))
    return handler_bot, payment


@pytest.fixture(autouse=True)
def _cleanup():
    clear_state(1001)
    admin_handlers._pending_admin_actions.clear()
    admin_handlers.user_accounts.clear()
    yield
    clear_state(1001)
    admin_handlers._pending_admin_actions.clear()
    admin_handlers.user_accounts.clear()


def common_patches():
    return (
        patch("handlers.admin_handlers.require_admin", new=AsyncMock(return_value=True)),
        patch("handlers.admin_handlers.AdminAuditLog.record_attempt", return_value="audit"),
        patch("handlers.admin_handlers._audit_result", return_value=True),
    )




def test_admin_panel_renders_english_from_saved_language(handler_bot, event_factory):
    bot, _ = register(handler_bot)
    event = event_factory(data=b"admin_panel")
    with patch("handlers.admin_handlers.DataManager.is_admin", return_value=True), patch(
        "handlers.admin_handlers.DataManager.get_user_language", return_value="en"
    ), patch("handlers.admin_handlers.DataManager.get_all_subscription_users", return_value=[]), patch(
        "handlers.admin_handlers.edit_or_respond", new=AsyncMock()
    ) as edit:
        run(bot.find("admin_panel")(event))
    assert "Admin Console" in edit.await_args.args[1]
    labels = [button.text for row in edit.await_args.kwargs["buttons"] for button in row]
    assert "Audit log" in labels
    assert "Back" in labels


















def queue(action="subscription.grant", before=None, params=None):
    return admin_handlers._queue_admin_action(
        1001,
        action,
        2,
        params or {"plan_id": "go", "days": 30, "quota": 2},
        before,
        audit_id="audit",
    )


def test_admin_action_cancel_missing_and_success(handler_bot, event_factory):
    bot, _ = register(handler_bot)
    missing = event_factory(data=b"admin_action_cancel_bad")
    with common_patches()[0]:
        run(bot.find("admin_action_cancel")(missing))
    pending = queue()
    success = event_factory(data=f"admin_action_cancel_{pending['token']}".encode())
    with common_patches()[0], common_patches()[2], patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(bot.find("admin_action_cancel")(success))
    edit.assert_awaited_once()


@pytest.mark.parametrize("action", ["subscription.grant", "subscription.delete", "accounts.suspend", "unknown"])
def test_admin_action_confirm_variants(handler_bot, event_factory, action):
    bot, _ = register(handler_bot)
    before = None
    params = {"plan_id": "go", "days": 30, "quota": 2}
    if action == "unknown":
        pending = queue()
        pending["action"] = "unknown"
    else:
        pending = queue(action, before, params)
    event = event_factory(data=f"admin_action_confirm_{pending['token']}".encode())
    with common_patches()[0], patch(
        "handlers.admin_handlers.DataManager.get_subscription", return_value=before
    ), patch("handlers.admin_handlers.DataManager.grant_subscription", return_value=True), patch(
        "handlers.admin_handlers.DataManager.delete_subscription", return_value=True
    ), patch("handlers.admin_handlers.AccountManager.suspend_user_accounts", new=AsyncMock(return_value=2)), patch(
        "handlers.admin_handlers.AccountManager.resume_selected_accounts", new=AsyncMock()
    ), patch("handlers.admin_handlers._audit_result", return_value=True), patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(bot.find("admin_action_confirm")(event))
    edit.assert_awaited_once()


def test_admin_action_confirm_state_changed(handler_bot, event_factory):
    bot, _ = register(handler_bot)
    pending = queue(before={"plan": "go"})
    event = event_factory(data=f"admin_action_confirm_{pending['token']}".encode())
    with common_patches()[0], patch(
        "handlers.admin_handlers.DataManager.get_subscription", return_value={"plan": "pro"}
    ), common_patches()[2]:
        run(bot.find("admin_action_confirm")(event))
    assert event.answer.await_args.kwargs == {"alert": True}




@pytest.mark.parametrize("case", ["admin", "missing", "existing"])
def test_user_subscription_menu(handler_bot, event_factory, case):
    bot, _ = register(handler_bot)
    event = event_factory(data=b"admin_user_subscription_2")
    subscription = None if case == "missing" else {"active": case == "existing", "plan_id": "go", "expires_at": "2030"}
    with common_patches()[0], patch("handlers.admin_handlers.DataManager.is_admin", return_value=case == "admin"), patch(
        "handlers.admin_handlers.DataManager.get_subscription", return_value=subscription
    ), patch("handlers.admin_handlers.safe_edit", new=AsyncMock()) as edit:
        run(bot.find("admin_user_subscription")(event))
    if case == "admin":
        edit.assert_not_awaited()
    else:
        edit.assert_awaited_once()




@pytest.mark.parametrize("exists", [False, True])
def test_user_delete_prompt(handler_bot, event_factory, exists):
    bot, _ = register(handler_bot)
    event = event_factory(data=b"admin_user_delete_2")
    with common_patches()[0], patch(
        "handlers.admin_handlers.DataManager.get_subscription",
        return_value={"plan_id": "go", "expires_at": "2030"} if exists else None,
    ), patch("handlers.admin_handlers.AdminAuditLog.record_attempt", return_value="audit"), patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(bot.find("admin_user_delete")(event))
    assert edit.await_count == int(exists)


@pytest.mark.parametrize("name", ["admin_user_reload", "admin_user_resume"])
@pytest.mark.parametrize("fails", [False, True])
def test_user_runtime_actions(handler_bot, event_factory, name, fails):
    bot, _ = register(handler_bot)
    event = event_factory(data=(b"admin_user_reload_2" if name.endswith("reload") else b"admin_user_resume_2"))
    reload_mock = AsyncMock(side_effect=RuntimeError("bad")) if fails else AsyncMock(return_value={"total": 1, "success": 1, "failed": 0})
    resume_mock = AsyncMock(side_effect=RuntimeError("bad")) if fails else AsyncMock(return_value=1)
    with common_patches()[0], common_patches()[1], common_patches()[2], patch(
        "handlers.admin_handlers.AccountManager.reload_user_accounts_detail", new=reload_mock
    ), patch("handlers.admin_handlers.AccountManager.resume_selected_accounts", new=resume_mock), patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(bot.find(name)(event))
    edit.assert_awaited_once()




def test_audit_callbacks(handler_bot, event_factory, tmp_path):
    bot, _ = register(handler_bot)
    bot.send_file = AsyncMock()
    query = {"items": [{"audit_id": "abc", "result": "success", "action": "x", "target_id": "2"}], "total": 1, "page": 0, "max_page": 0}
    with common_patches()[0], patch("handlers.admin_handlers.AdminAuditLog.query", return_value=query), patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(bot.find("admin_audit")(event_factory(data=b"admin_audit_0")))
        run(bot.find("admin_audit_clear")(event_factory(data=b"admin_audit_clear")))
    assert edit.await_count == 2

    with common_patches()[0], patch("handlers.admin_handlers.safe_edit", new=AsyncMock()):
        run(bot.find("admin_audit_filter")(event_factory(data=b"admin_audit_filter")))

    for entries in ([], [{"audit_id": "abc"}]):
        detail = event_factory(data=b"admin_audit_detail_abc")
        with common_patches()[0], patch("handlers.admin_handlers.AdminAuditLog.get_by_audit_id", return_value=entries), patch(
            "handlers.admin_handlers.safe_edit", new=AsyncMock()
        ):
            run(bot.find("admin_audit_detail")(detail))

    path = tmp_path / "audit.jsonl"
    path.write_text("{}", encoding="utf-8")
    original_bytes = path.read_bytes()
    with common_patches()[0], patch("handlers.admin_handlers.AdminAuditLog.record_attempt", return_value="audit"), patch(
        "handlers.admin_handlers.AdminAuditLog.prune"
    ), patch("handlers.admin_handlers.audit_file_path", return_value=str(path)), patch(
        "handlers.admin_handlers._audit_result", return_value=True
    ):
        run(bot.find("admin_audit_download")(event_factory(data=b"admin_audit_download")))
    bot.send_file.assert_awaited_once()
    assert path.read_bytes() == original_bytes

    entries = [{
        "audit_id": "abc", "timestamp": "2026-01-01", "admin_id": 1,
        "action": "order.recheck", "target_type": "order", "target_id": "o1",
        "result": "success", "before": None, "after": None, "metadata": {},
        "error": None,
    }]
    detail = event_factory(data=b"admin_audit_detail_abc")
    with common_patches()[0], patch(
        "handlers.admin_handlers.DataManager.get_user_language", return_value="en"
    ), patch("handlers.admin_handlers.AdminAuditLog.get_by_audit_id", return_value=entries), patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ) as edit:
        run(bot.find("admin_audit_detail")(detail))
    assert "Audit details" in edit.await_args.args[1]


def config_catalog():
    return {
        "go": {"price": "1", "quota": 2},
        "plus": {"price": "2", "quota": 10, "addon_unit_price": "0.2", "min_addon": 5},
        "pro": {"price": "3", "quota": None},
    }


def config_periods():
    return {30: {"discount_percent": "0"}, 90: {"discount_percent": "5"}, 180: {"discount_percent": "10"}, 365: {"discount_percent": "15"}}






@pytest.mark.parametrize("success", [False, True])
def test_reminder_settings_and_update(handler_bot, event_factory, success):
    bot, _ = register(handler_bot)
    with common_patches()[0], patch("handlers.admin_handlers.DataManager.get_expiry_reminder_days", return_value=3), patch(
        "handlers.admin_handlers.DataManager.get_expiring_subscription_users", return_value=[]
    ), patch("handlers.admin_handlers.DataManager.set_expiry_reminder_days", return_value=success), patch(
        "handlers.admin_handlers.AdminAuditLog.record_attempt", return_value="audit"
    ), patch("handlers.admin_handlers._audit_result", return_value=True), patch(
        "handlers.admin_handlers.safe_edit", new=AsyncMock()
    ):
        run(bot.find("admin_reminder_settings")(event_factory(data=b"admin_reminder_settings")))
        run(bot.find("set_reminder_days")(event_factory(data=b"set_reminder_7")))




@pytest.mark.parametrize("text,existing", [("/delsub", True), ("/delsub x", True), ("/delsub 2", False), ("/delsub 2", True)])
def test_delsub_command_inputs(handler_bot, event_factory, text, existing):
    bot, _ = register(handler_bot)
    event = event_factory(text=text)
    with common_patches()[0], patch("handlers.admin_handlers.AdminAuditLog.record_attempt", return_value="audit"), patch(
        "handlers.admin_handlers._audit_result", return_value=True
    ), patch("handlers.admin_handlers.DataManager.is_admin", return_value=False), patch(
        "handlers.admin_handlers.DataManager.get_subscription", return_value={"plan_id": "go"} if existing else None
    ):
        run(bot.find("delsub_command")(event))
    event.respond.assert_awaited_once()


