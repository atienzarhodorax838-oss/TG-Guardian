# 项目由小辞t.me/APL520与Claude共同开发支持二改
"""Send and edit messages that carry inline keyboards as embedded rich messages.

A Telethon message with buttons is converted to a Bot API rich message when every
button can be expressed as a RichMessageButton. Anything else (media, replies,
buttons that have no rich equivalent, missing token) returns None so the caller
keeps the original Telethon call.
"""

from __future__ import annotations

import logging
from collections import OrderedDict

from telethon.tl import types as tl

import settings as app_settings
from rich_messages import BotApiMessageRef, RichMessageButton, TelegramRichMessageClient

logger = logging.getLogger(__name__)

_MAX_REMEMBERED = 5000
# (chat_id, message_id) of messages this process sent as rich messages.
_remembered: "OrderedDict[tuple[int, int], bool]" = OrderedDict()
# Keyword arguments the rich path understands; anything else means "use Telethon".
SUPPORTED_KWARGS = frozenset({"buttons", "parse_mode", "link_preview"})


class UnsupportedKeyboard(Exception):
    """A button has no rich-message equivalent."""


def _remember(chat_id: int, message_id: int) -> None:
    _remembered[(chat_id, message_id)] = True
    while len(_remembered) > _MAX_REMEMBERED:
        _remembered.popitem(last=False)


def is_rich_message(chat_id, message_id) -> bool:
    return (chat_id, message_id) in _remembered


def token() -> str:
    return app_settings.BOT_TOKEN or ""


def keyboard_rows(buttons) -> list:
    """Telethon accepts a button, a flat list (one row) or a list of rows."""
    if buttons is None:
        return []
    if not isinstance(buttons, (list, tuple)):
        return [[buttons]]
    if buttons and not isinstance(buttons[0], (list, tuple)):
        return [list(buttons)]
    return [list(row) for row in buttons]


def _style(button):
    style = getattr(button, "style", None)
    if style is None:
        return None
    if getattr(style, "bg_danger", None):
        return "danger"
    if getattr(style, "bg_success", None):
        return "success"
    if getattr(style, "bg_primary", None):
        return "primary"
    return None


def _convert(button) -> RichMessageButton:
    style = getattr(button, "style", None)
    icon = getattr(style, "icon", None)
    fallback = getattr(button, "_emoji_fallback", None)  # set by the Button wrapper
    text = button.text or ""
    if fallback:
        # The emoji goes back into the label; the rich renderer makes it a custom emoji.
        text = f"{fallback} {text}".strip()
    extra = {}
    if isinstance(button, tl.KeyboardButtonCallback):
        extra["callback_data"] = button.data.decode("utf-8")
    elif isinstance(button, tl.KeyboardButtonUrl):
        extra["url"] = button.url
    elif isinstance(button, tl.KeyboardButtonSwitchInline):
        if button.same_peer:
            extra["switch_inline_query_current_chat"] = button.query
        else:
            extra["switch_inline_query"] = button.query
    else:
        raise UnsupportedKeyboard(type(button).__name__)
    if icon and not fallback:
        extra["icon_id"] = str(icon)
    return RichMessageButton(text=text, style=_style(button), **extra)


def to_rich_rows(buttons):
    """Rich-message rows for a Telethon keyboard, or None if it cannot be converted."""
    try:
        return [[_convert(button) for button in row] for row in keyboard_rows(buttons) if row]
    except (UnsupportedKeyboard, ValueError, UnicodeDecodeError, AttributeError):
        return None


def chat_id_of(entity):
    """Bot API chat id for a private chat (groups and channels are not routed)."""
    if isinstance(entity, bool):
        return None
    if isinstance(entity, int):
        return entity
    if isinstance(entity, (tl.Chat, tl.Channel, tl.InputPeerChat, tl.InputPeerChannel)):
        return None
    for attr in ("user_id", "id"):
        value = getattr(entity, attr, None)
        if isinstance(value, int) and not isinstance(value, bool):
            return value
    return None


def message_id_of(message):
    if isinstance(message, int) and not isinstance(message, bool):
        return message
    value = getattr(message, "id", None)
    return value if isinstance(value, int) else None


async def send(entity, html_text: str, buttons):
    """Send as a rich message. Returns a deletable ref, or None to use Telethon."""
    bot_token, chat_id = token(), chat_id_of(entity)
    if not bot_token or chat_id is None:
        return None
    rows = to_rich_rows(buttons)
    if rows is None:
        return None
    try:
        async with TelegramRichMessageClient(bot_token) as client:
            result = await client.send_rich_message(chat_id, html_text, rows)
        message_id = int(result["message_id"])
    except Exception:
        logger.warning("富消息发送失败，回退到普通消息: chat_id=%s", chat_id, exc_info=True)
        return None
    _remember(chat_id, message_id)
    return BotApiMessageRef(bot_token, chat_id, message_id)


async def edit(entity, message, html_text: str, buttons):
    """Edit as a rich message. Returns a ref, or None to use Telethon.

    buttons=None keeps a rich message rich (without buttons); it is only routed
    here when the message was sent as a rich message by this process.
    """
    bot_token, chat_id, message_id = token(), chat_id_of(entity), message_id_of(message)
    if not bot_token or chat_id is None or message_id is None:
        return None
    if buttons is None and not is_rich_message(chat_id, message_id):
        return None
    rows = to_rich_rows(buttons)
    if rows is None:
        return None
    try:
        async with TelegramRichMessageClient(bot_token) as client:
            await client.edit_rich_message(chat_id, message_id, html_text, rows)
    except Exception as error:
        if "not modified" in str(error).lower():
            return BotApiMessageRef(bot_token, chat_id, message_id)  # no-op edit
        logger.warning("富消息编辑失败，回退到普通消息: chat_id=%s", chat_id, exc_info=True)
        return None
    _remember(chat_id, message_id)
    return BotApiMessageRef(bot_token, chat_id, message_id)
