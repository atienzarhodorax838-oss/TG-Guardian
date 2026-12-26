# 项目由小辞t.me/APL520与Claude共同开发支持二改
"""管理员面板：托管账号与服务器存储管理。

- 查看所有用户的托管账号，以及每个账号占用的服务器空间。
- 对单个账号执行：踢出其他设备 / 注销 Telegram 账号 / 删除托管（释放本地空间）。
- 对单个用户执行：删除该用户全部托管账号。
- 存储总览：会话目录总占用、备份文件占用，并按用户排序；可清理过期备份。
- 所有危险操作都需要二次确认（5 分钟内有效），并写入管理员审计日志。
实际执行复用 AccountManager 中已有的方法，与用户自己操作时的行为一致。
"""
from __future__ import annotations

import asyncio
import logging
import os
import secrets
import time
from datetime import datetime, timedelta

from telethon import events
from telethon.tl.custom import Button

import settings as config
from accounts.account_manager import AccountManager, user_accounts
from accounts.account_session_files import session_related_paths
from handlers.handler_utils import back_button, pagination_buttons, paginate_items, require_admin, safe_edit
from localization import t
from storage.admin_audit import AdminAuditLog, _sanitize_error, mask_phone
from storage.data_manager import DataManager

logger = logging.getLogger(__name__)

PAGE_SIZE = 10
PENDING_TTL_SECONDS = 5 * 60
BACKUP_RETENTION_DAYS = 30
BACKUP_SUBDIR = "backup"
_pending_account_actions: dict[int, dict] = {}
_ACCOUNT_AUDIT = {
    "kick": ("account.kick_sessions", "hosted_account"),
    "logout": ("account.logout", "hosted_account"),
    "delete": ("account.delete_local", "hosted_account"),
    "clear_owner": ("user.clear_hosted", "user"),
    "clean_backups": ("storage.clean_backups", "storage"),
}


def _language(user_id: int) -> str:
    return DataManager.get_user_language(user_id)


def _digits(phone: str) -> str:
    return AccountManager._digits_only(phone)


def _fmt_size(num_bytes: int) -> str:
    size = float(num_bytes or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def _file_size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def _account_bytes(info: dict) -> int:
    session_file = (info or {}).get("session_file")
    if not session_file:
        return 0
    return sum(_file_size(p) for p in session_related_paths(os.path.join(config.SESSIONS_DIR, session_file)))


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


def _owner_rows(owner: int):
    return [(phone, info) for row_owner, phone, info in _hosted_rows() if row_owner == owner]


def _storage_summary() -> dict:
    """Walk the sessions directory: total, active, backup usage and per-owner usage."""
    base = config.SESSIONS_DIR
    summary = {"total": 0, "active": 0, "backup": 0, "backup_count": 0, "owners": {}}
    if not os.path.isdir(base):
        return summary
    for root, _dirs, files in os.walk(base):
        in_backup = os.path.relpath(root, base).split(os.sep)[0] == BACKUP_SUBDIR
        for name in files:
            size = _file_size(os.path.join(root, name))
            summary["total"] += size
            if in_backup:
                summary["backup"] += size
                summary["backup_count"] += 1
            else:
                summary["active"] += size
            prefix = name.split("_", 1)[0]
            if prefix.isdigit():
                summary["owners"][int(prefix)] = summary["owners"].get(int(prefix), 0) + size
    return summary


def _expired_backups(days: int = BACKUP_RETENTION_DAYS):
    """Backup files older than the retention window, as (path, size)."""
    backup_dir = os.path.join(config.SESSIONS_DIR, BACKUP_SUBDIR)
    if not os.path.isdir(backup_dir):
        return []
    cutoff = time.time() - timedelta(days=days).total_seconds()
    expired = []
    for name in os.listdir(backup_dir):
        path = os.path.join(backup_dir, name)
        try:
            if os.path.isfile(path) and os.path.getmtime(path) < cutoff:
                expired.append((path, os.path.getsize(path)))
        except OSError:
            continue
    return expired


def _status_text(info: dict, language: str) -> str:
    status = "online" if info.get("runtime_status") == "online" else "offline"
    return t(language, f"admin.accounts.status.{status}")


def _protection_text(info: dict, language: str) -> str:
    return t(language, f"admin.accounts.protection.{'on' if info.get('anti_login') else 'off'}")


def _finish_audit(pending: dict, result: str, error=None, metadata=None) -> bool:
    """Record the outcome of a pending action with full actor and target information."""
    return AdminAuditLog.record_result(
        pending["audit_id"], result, error=error, metadata=metadata,
        admin_id=pending["admin_id"], action=pending["audit_action"],
        target_type=pending["target_type"], target_id=pending["target_id"],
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
    """Register the hosted-account and storage console callbacks (called from setup_admin_handlers)."""

    async def _render_list(event, page: int = 0):
        language = _language(event.sender_id)
        rows = _hosted_rows()
        items, page, max_page = paginate_items(rows, page, PAGE_SIZE)
        online = sum(1 for _, _, info in rows if info.get("runtime_status") == "online")
        buttons = []
        for owner, phone, info in items:
            icon = "🟢" if info.get("runtime_status") == "online" else "⚪"
            label = f"{icon} {mask_phone(phone)} · {owner} · {_fmt_size(_account_bytes(info))}"
            buttons.append([Button.inline(
                label[:58], f"admin_acc_{owner}_{_digits(phone)}".encode(), style="primary"
            )])
        nav = pagination_buttons("admin_accounts", page, max_page, language)
        if nav:
            buttons.append(nav)
        buttons.append([Button.inline(t(language, "admin.accounts.storage_button"), b"admin_storage", style="primary")])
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
            [Button.inline(t(language, "admin.accounts.delete_button"), f"admin_acc_delete_{owner}_{digits}".encode(), style="primary")],
            [Button.inline(t(language, "admin.accounts.logout_button"), f"admin_acc_logout_{owner}_{digits}".encode(), style="danger")],
            [back_button(f"admin_owner_{owner}".encode(), language=language)],
        ]
        await safe_edit(
            event,
            t(
                language, "admin.accounts.detail", phone=mask_phone(phone), owner=owner,
                status=_status_text(info, language), protection=_protection_text(info, language),
                size=_fmt_size(_account_bytes(info)),
            ),
            buttons=buttons,
        )

    async def _render_owner(event, owner: int):
        language = _language(event.sender_id)
        rows = _owner_rows(owner)
        total = sum(_account_bytes(info) for _, info in rows)
        buttons = []
        for phone, info in rows:
            icon = "🟢" if info.get("runtime_status") == "online" else "⚪"
            label = f"{icon} {mask_phone(phone)} · {_fmt_size(_account_bytes(info))}"
            buttons.append([Button.inline(label[:58], f"admin_acc_{owner}_{_digits(phone)}".encode(), style="primary")])
        if rows:
            buttons.append([Button.inline(
                t(language, "admin.accounts.owner_clear_button"),
                f"admin_owner_clear_{owner}".encode(), style="danger",
            )])
        buttons.append([back_button(b"admin_storage", language=language)])
        await safe_edit(
            event,
            t(language, "admin.accounts.owner_title", owner=owner, count=len(rows), size=_fmt_size(total)),
            buttons=buttons,
        )

    async def _render_storage(event):
        language = _language(event.sender_id)
        summary = _storage_summary()
        owners = sorted(summary["owners"].items(), key=lambda item: item[1], reverse=True)[:10]
        buttons = []
        for owner, size in owners:
            buttons.append([Button.inline(
                f"{owner} · {len(user_accounts.get(owner, {}) or {})} · {_fmt_size(size)}"[:58],
                f"admin_owner_{owner}".encode(), style="primary",
            )])
        expired = _expired_backups()
        if expired:
            buttons.append([Button.inline(
                t(language, "admin.accounts.clean_backups_button", days=BACKUP_RETENTION_DAYS),
                b"admin_clean_backups", style="danger",
            )])
        buttons.append([Button.inline(t(language, "admin.accounts.list_button"), b"admin_accounts_0", style="primary")])
        buttons.append([back_button(b"admin_panel", language=language)])
        await safe_edit(
            event,
            t(
                language, "admin.accounts.storage_title", total=_fmt_size(summary["total"]),
                active=_fmt_size(summary["active"]), backup=_fmt_size(summary["backup"]),
                backup_count=summary["backup_count"],
            ),
            buttons=buttons,
        )

    def _start_request(admin_id: int, kind: str, owner: int = 0, phone: str = "", digits: str = "", preview=None):
        """Record a pending action and its audit attempt; returns the confirm token."""
        previous = _pending_account_actions.pop(admin_id, None)
        if previous:
            _finish_audit(previous, "cancelled", error="replaced_by_new_action")
        audit_action, target_type = _ACCOUNT_AUDIT[kind]
        target_id = owner if target_type != "storage" else BACKUP_SUBDIR
        audit_id = AdminAuditLog.record_attempt(
            admin_id, audit_action, target_type, target_id,
            metadata={"phone": phone, "confirmation_required": True} if phone else {"confirmation_required": True},
        )
        token = secrets.token_hex(6)
        _pending_account_actions[admin_id] = {
            "token": token, "admin_id": admin_id, "kind": kind,
            "audit_action": audit_action, "target_type": target_type, "target_id": target_id,
            "audit_id": audit_id, "owner": owner, "phone": phone, "digits": digits,
            "preview": preview, "created_at": time.time(),
        }
        return token

    @bot.on(events.CallbackQuery(pattern=rb"admin_accounts_\d+$"))
    async def admin_accounts_list(event):
        if not await require_admin(event, alert=True):
            return
        page = int(event.data.decode().rsplit("_", 1)[1])
        await event.answer()
        await _render_list(event, page)

    @bot.on(events.CallbackQuery(pattern=rb"admin_storage$"))
    async def admin_storage(event):
        if not await require_admin(event, alert=True):
            return
        await event.answer()
        await _render_storage(event)

    @bot.on(events.CallbackQuery(pattern=rb"admin_owner_\d+$"))
    async def admin_owner(event):
        if not await require_admin(event, alert=True):
            return
        owner = int(event.data.decode().removeprefix("admin_owner_"))
        await event.answer()
        await _render_owner(event, owner)

    @bot.on(events.CallbackQuery(pattern=rb"admin_acc_\d+_\d+$"))
    async def admin_account_detail(event):
        if not await require_admin(event, alert=True):
            return
        _, _, owner, digits = event.data.decode().split("_")
        await event.answer()
        await _render_detail(event, int(owner), digits)

    @bot.on(events.CallbackQuery(pattern=rb"admin_acc_(kick|logout|delete)_\d+_\d+$"))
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
        token = _start_request(int(event.sender_id), kind, owner, phone, digits)
        await event.answer()
        await safe_edit(
            event,
            t(language, f"admin.accounts.{kind}_confirm", phone=mask_phone(phone), owner=owner),
            buttons=[
                [
                    Button.inline(t(language, "admin.common.confirm"), f"admin_acc_run_{token}".encode(),
                                  style="danger" if kind in ("logout", "delete") else "primary"),
                    Button.inline(t(language, "admin.common.cancel"), f"admin_acc_cancel_{token}".encode(), style="primary"),
                ],
                [back_button(f"admin_acc_{owner}_{digits}".encode(), language=language)],
            ],
        )

    @bot.on(events.CallbackQuery(pattern=rb"admin_owner_clear_\d+$"))
    async def admin_owner_clear_request(event):
        if not await require_admin(event, alert=True):
            return
        language = _language(event.sender_id)
        owner = int(event.data.decode().removeprefix("admin_owner_clear_"))
        rows = _owner_rows(owner)
        if not rows:
            await event.answer(t(language, "admin.accounts.not_found"), alert=True)
            return
        token = _start_request(int(event.sender_id), "clear_owner", owner, preview=len(rows))
        await event.answer()
        await safe_edit(
            event,
            t(language, "admin.accounts.clear_owner_confirm", owner=owner, count=len(rows)),
            buttons=[
                [
                    Button.inline(t(language, "admin.common.confirm"), f"admin_acc_run_{token}".encode(), style="danger"),
                    Button.inline(t(language, "admin.common.cancel"), f"admin_acc_cancel_{token}".encode(), style="primary"),
                ],
                [back_button(f"admin_owner_{owner}".encode(), language=language)],
            ],
        )

    @bot.on(events.CallbackQuery(pattern=rb"admin_clean_backups$"))
    async def admin_clean_backups_request(event):
        if not await require_admin(event, alert=True):
            return
        language = _language(event.sender_id)
        expired = _expired_backups()
        if not expired:
            await event.answer(t(language, "admin.accounts.no_backups"), alert=True)
            return
        preview = {"count": len(expired), "bytes": sum(size for _, size in expired)}
        token = _start_request(int(event.sender_id), "clean_backups", preview=preview)
        await event.answer()
        await safe_edit(
            event,
            t(language, "admin.accounts.clean_backups_confirm", days=BACKUP_RETENTION_DAYS,
              count=preview["count"], size=_fmt_size(preview["bytes"])),
            buttons=[
                [
                    Button.inline(t(language, "admin.common.confirm"), f"admin_acc_run_{token}".encode(), style="danger"),
                    Button.inline(t(language, "admin.common.cancel"), f"admin_acc_cancel_{token}".encode(), style="primary"),
                ],
                [back_button(b"admin_storage", language=language)],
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
        back = (
            [back_button(b"admin_storage", language=language)]
            if pending["kind"] == "clean_backups"
            else [back_button(f"admin_acc_{pending['owner']}_{pending['digits']}".encode() if pending["digits"] else f"admin_owner_{pending['owner']}".encode(), language=language)]
        )
        await safe_edit(event, t(language, "admin.common.cancelled_text"), buttons=[back])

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
        kind, owner, phone = pending["kind"], pending["owner"], pending["phone"]
        back = [[back_button(f"admin_acc_{owner}_{pending['digits']}".encode(), language=language)]] if pending["digits"] \
            else [[back_button(b"admin_storage", language=language)]]
        if kind in ("kick", "logout", "delete"):
            found = _find_account(owner, pending["digits"])
            if not found:
                _finish_audit(pending, "failed", error="account_missing")
                await event.answer()
                await safe_edit(event, t(language, "admin.accounts.not_found"), buttons=back)
                return
        await event.answer(t(language, "admin.common.running"))
        try:
            if kind == "kick":
                message = await AccountManager.kick_other_sessions(owner, phone)
                ok = message == t(_language(owner), "hosting.sessions_kicked")
            elif kind == "logout":
                display_phone = found[1].get("display_phone", phone)
                message = await AccountManager.logout_saved_session(owner, phone)
                ok = message == t(_language(owner), "hosting.logout_done", phone=display_phone)
            elif kind == "delete":
                display_phone = found[1].get("display_phone", phone)
                message = await AccountManager.delete_account(owner, phone)
                ok = message == t(_language(owner), "hosting.account_deleted", phone=display_phone)
            elif kind == "clear_owner":
                ok_count, failed = 0, 0
                for index, (phone_key, info) in enumerate(_owner_rows(owner)):
                    if index:
                        await asyncio.sleep(1)
                    display_phone = info.get("display_phone", phone_key)
                    done = await AccountManager.delete_account(owner, phone_key)
                    if done == t(_language(owner), "hosting.account_deleted", phone=display_phone):
                        ok_count += 1
                    else:
                        failed += 1
                message = t(language, "admin.accounts.clear_done", ok=ok_count, failed=failed)
                ok = failed == 0
            elif kind == "clean_backups":
                removed, freed = 0, 0
                for path, size in _expired_backups():
                    try:
                        os.remove(path)
                        removed += 1
                        freed += size
                    except OSError:
                        continue
                message = t(language, "admin.accounts.backups_cleaned", count=removed, size=_fmt_size(freed))
                ok = True
            else:
                raise RuntimeError("unknown_action")
        except Exception as exc:  # the console must never be left stuck on an error
            logger.exception("管理员存储/账号操作失败: kind=%s owner=%s", kind, owner)
            _finish_audit(pending, "failed", error=_sanitize_error(str(exc)) or exc.__class__.__name__)
            await safe_edit(event, t(language, "admin.common.failed_safe"), buttons=back)
            return

        _finish_audit(
            pending, "success" if ok else "failed",
            error=None if ok else _sanitize_error(message),
            metadata={"kind": kind, "result": "ok" if ok else "rejected"},
        )
        await safe_edit(event, message, buttons=back)
