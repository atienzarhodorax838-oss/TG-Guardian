# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。

"""管理员面板：查看全部托管账号，并对单个账号执行“踢出其他设备”或“注销”。

- 列表覆盖所有用户的托管账号（不再需要逐个用户进入查找，也无需登录服务器查看）。
- 两个危险操作都需要二次确认（5 分钟内有效），并写入管理员审计日志。
- 实际执行复用 AccountManager 中已有的 kick_other_sessions / logout_saved_session，
  与用户自己在机器人里点击时的行为完全一致。
"""
from __future__ import annotations

import logging
import secrets
import time

from telethon import events
from telethon.tl.custom import Button

from accounts.account_manager import AccountManager, user_accounts
from handlers.handler_utils import back_button, pagination_buttons, paginate_items, require_admin, safe_edit
from localization import t
from storage.admin_audit import AdminAuditLog, _sanitize_error, mask_phone
from storage.data_manager import DataManager

logger = logging.getLogger(__name__)

PAGE_SIZE = 10
PENDING_TTL_SECONDS = 5 * 60
_pending_account_actions: dict[int, dict] = {}
_AUDIT_ACTIONS = {"kick": "account.kick_sessions", "logout": "account.logout"}


def _language(user_id: int) -> str:
    return DataManager.get_user_language(user_id)


def _digits(phone: str) -> str:
    return AccountManager._digits_only(phone)


def _hosted_rows():
    """Every hosted account as (owner_id, phone, info), ordered by owner then phone."""
    rows = []
    for owner, accounts in user_accounts.items():
        if not str(owner).isdigit():
            continue
        for phone, info in (accounts or {}).items():
            rows.append((int(owner), phone, info if isinstance(info, dict) else {}))
    rows.sort(key=lambda row: (row[0], row[1]))
    return rows


def _find_account(owner: int, digits: str):
    """Return (phone, info) for the account whose digits match, or None if it no longer exists."""
    for row_owner, phone, info in _hosted_rows():
        if row_owner == owner and _digits(phone) == digits:
            return phone, info
    return None


def _status_text(info: dict, language: str) -> str:
    status = "online" if info.get("runtime_status") == "online" else "offline"
    return t(language, f"admin.accounts.status.{status}")


def _protection_text(info: dict, language: str) -> str:
    key = "on" if info.get("anti_login") else "off"
    return t(language, f"admin.accounts.protection.{key}")


def _finish_audit(pending: dict, result: str, error=None, metadata=None) -> bool:
    """Record the outcome of a pending account action (always with full actor/target info)."""
    return AdminAuditLog.record_result(
        pending["audit_id"], result, error=error, metadata=metadata,
        admin_id=pending["admin_id"], action=pending["audit_action"],
        target_type="hosted_account", target_id=pending["owner"],
    )


def _take_pending(admin_id: int, token: str):
    pending = _pending_account_actions.get(int(admin_id))
    if not pending or pending.get("token") != token:
        return None, "missing"
    _pending_account_actions.pop(int(admin_id), None)
    if time.time() - float(pending["created_at"]) > PENDING_TTL_SECONDS:
        _finish_audit(pending, "cancelled", error="confirmation_expired")
        return None, "expired"
    return pending, None


def setup_admin_account_handlers(bot) -> None:
    """Register the hosted-account console callbacks (called from setup_admin_handlers)."""

    async def _render_list(event, page: int = 0):
        language = _language(event.sender_id)
        rows = _hosted_rows()
        items, page, max_page = paginate_items(rows, page, PAGE_SIZE)
        online = sum(1 for _, _, info in rows if info.get("runtime_status") == "online")
        buttons = []
        for owner, phone, info in items:
            icon = "🟢" if info.get("runtime_status") == "online" else "⚪"
            label = f"{icon} {mask_phone(phone)} · {owner}"
            buttons.append([Button.inline(
                label[:58], f"admin_acc_{owner}_{_digits(phone)}".encode(), style="primary"
            )])
        nav = pagination_buttons("admin_accounts", page, max_page, language)
        if nav:
            buttons.append(nav)
        buttons.append([back_button(b"admin_panel", language=language)])
        await safe_edit(
            event,
            t(
                language, "admin.accounts.list_title", total=len(rows), online=online,
                page=page + 1, pages=max_page + 1,
            ),
            buttons=buttons,
        )

    async def _render_detail(event, owner: int, digits: str):
        language = _language(event.sender_id)
        found = _find_account(owner, digits)
        if not found:
            await safe_edit(
                event, t(language, "admin.accounts.not_found"),
                buttons=[[back_button(b"admin_accounts_0", language=language)]],
            )
            return
        phone, info = found
        buttons = [
            [Button.inline(t(language, "admin.accounts.kick_button"), f"admin_acc_kick_{owner}_{digits}".encode(), style="primary")],
            [Button.inline(t(language, "admin.accounts.logout_button"), f"admin_acc_logout_{owner}_{digits}".encode(), style="danger")],
            [back_button(b"admin_accounts_0", language=language)],
        ]
        await safe_edit(
            event,
            t(
                language, "admin.accounts.detail", phone=mask_phone(phone), owner=owner,
                status=_status_text(info, language), protection=_protection_text(info, language),
            ),
            buttons=buttons,
        )

    @bot.on(events.CallbackQuery(pattern=rb"admin_accounts_\d+$"))
    async def admin_accounts_list(event):
        if not await require_admin(event, alert=True):
            return
        page = int(event.data.decode().rsplit("_", 1)[1])
        await event.answer()
        await _render_list(event, page)

    @bot.on(events.CallbackQuery(pattern=rb"admin_acc_\d+_\d+$"))
    async def admin_account_detail(event):
        if not await require_admin(event, alert=True):
            return
        _, _, owner, digits = event.data.decode().split("_")
        await event.answer()
        await _render_detail(event, int(owner), digits)

    @bot.on(events.CallbackQuery(pattern=rb"admin_acc_(kick|logout)_\d+_\d+$"))
    async def admin_account_request(event):
        if not await require_admin(event, alert=True):
            return
        language = _language(event.sender_id)
        _, _, kind, owner, digits = event.data.decode().split("_")
        owner = int(owner)
        found = _find_account(owner, digits)
        if not found:
            await event.answer(t(language, "admin.accounts.not_found"), alert=True)
            return
        phone, _info = found
        admin_id = int(event.sender_id)

        previous = _pending_account_actions.pop(admin_id, None)
        if previous:
            _finish_audit(previous, "cancelled", error="replaced_by_new_action")
        audit_action = _AUDIT_ACTIONS[kind]
        audit_id = AdminAuditLog.record_attempt(
            admin_id, audit_action, "hosted_account", owner,
            metadata={"phone": phone, "confirmation_required": True},
        )
        token = secrets.token_hex(6)
        _pending_account_actions[admin_id] = {
            "token": token,
            "admin_id": admin_id,
            "kind": kind,
            "audit_action": audit_action,
            "audit_id": audit_id,
            "owner": owner,
            "phone": phone,
            "digits": digits,
            "created_at": time.time(),
        }
        await event.answer()
        await safe_edit(
            event,
            t(
                language, f"admin.accounts.{kind}_confirm",
                phone=mask_phone(phone), owner=owner,
            ),
            buttons=[
                [
                    Button.inline(t(language, "admin.common.confirm"), f"admin_acc_run_{token}".encode(), style="danger" if kind == "logout" else "primary"),
                    Button.inline(t(language, "admin.common.cancel"), f"admin_acc_cancel_{token}".encode(), style="primary"),
                ],
                [back_button(f"admin_acc_{owner}_{digits}".encode(), language=language)],
            ],
        )

    @bot.on(events.CallbackQuery(pattern=rb"admin_acc_cancel_[0-9a-f]+$"))
    async def admin_account_cancel(event):
        if not await require_admin(event, alert=True):
            return
        language = _language(event.sender_id)
        token = event.data.decode().removeprefix("admin_acc_cancel_")
        pending, _error = _take_pending(event.sender_id, token)
        if not pending:
            await event.answer(t(language, "admin.common.expired_or_processed"), alert=True)
            return
        _finish_audit(pending, "cancelled", error="cancelled_by_admin")
        await event.answer(t(language, "admin.common.cancelled"))
        await safe_edit(
            event, t(language, "admin.common.cancelled_text"),
            buttons=[[back_button(f"admin_acc_{pending['owner']}_{pending['digits']}".encode(), language=language)]],
        )

    @bot.on(events.CallbackQuery(pattern=rb"admin_acc_run_[0-9a-f]+$"))
    async def admin_account_run(event):
        if not await require_admin(event, alert=True):
            return
        language = _language(event.sender_id)
        token = event.data.decode().removeprefix("admin_acc_run_")
        pending, error = _take_pending(event.sender_id, token)
        if not pending:
            await event.answer(
                t(language, "admin.common.confirm_expired") if error == "expired"
                else t(language, "admin.common.expired_or_processed"),
                alert=True,
            )
            return
        owner, phone, digits, kind = pending["owner"], pending["phone"], pending["digits"], pending["kind"]
        back = [[back_button(f"admin_acc_{owner}_{digits}".encode(), language=language)]]
        found = _find_account(owner, digits)
        if not found:
            _finish_audit(pending, "failed", error="account_missing")
            await event.answer()
            await safe_edit(event, t(language, "admin.accounts.not_found"), buttons=back)
            return

        await event.answer(t(language, "admin.common.running"))
        owner_language = _language(owner)
        display_phone = found[1].get("display_phone", phone)
        try:
            if kind == "kick":
                message = await AccountManager.kick_other_sessions(owner, phone)
                ok = message == t(owner_language, "hosting.sessions_kicked")
            else:
                message = await AccountManager.logout_saved_session(owner, phone)
                ok = message == t(owner_language, "hosting.logout_done", phone=display_phone)
        except Exception as exc:  # the operation itself must never leave the console stuck
            logger.exception("管理员账号操作失败: kind=%s owner=%s", kind, owner)
            _finish_audit(pending, "failed", error=_sanitize_error(str(exc)) or exc.__class__.__name__)
            await safe_edit(event, t(language, "admin.common.failed_safe"), buttons=back)
            return

        _finish_audit(
            pending, "success" if ok else "failed",
            error=None if ok else _sanitize_error(message),
            metadata={"kind": kind, "result": "ok" if ok else "rejected"},
        )
        await safe_edit(event, message, buttons=back)
