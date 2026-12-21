# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。

"""Telegram Bot API Rich Messages helper (Bot API 10.3+).

This module is deliberately separate from Telethon's MTProto transport.
RichMessageButton objects are embedded in InputRichMessage HTML using
Telegram's <tg-button-row>/<tg-button> syntax and sent via sendRichMessage.
"""
from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Any, Iterable, Optional

import aiohttp

_ALLOWED_STYLES = {"danger", "success", "primary", "link"}
_ALLOWED_TYPES = {
    "callback_data", "url", "copy_text", "disabled",
    "web_app", "login_url", "switch_inline_query",
    "switch_inline_query_current_chat",
}


@dataclass(frozen=True)
class RichMessageButton:
    """A Bot API RichMessageButton definition."""
    text: str
    callback_data: Optional[str] = None
    url: Optional[str] = None
    style: Optional[str] = "primary"
    copy_text: Optional[str] = None
    disabled: bool = False
    web_app_url: Optional[str] = None
    login_url: Optional[str] = None
    switch_inline_query: Optional[str] = None
    switch_inline_query_current_chat: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.text or len(self.text) > 256:
            raise ValueError("按钮文本必须为 1-256 个字符")
        if self.style is not None and self.style not in _ALLOWED_STYLES:
            raise ValueError(f"不支持的按钮样式: {self.style}")
        targets = [
            self.callback_data is not None, self.url is not None,
            self.copy_text is not None, self.disabled,
            self.web_app_url is not None, self.login_url is not None,
            self.switch_inline_query is not None,
            self.switch_inline_query_current_chat is not None,
        ]
        if sum(targets) != 1:
            raise ValueError("RichMessageButton 必须且只能指定一种按钮动作")
        if self.callback_data is not None and not 1 <= len(self.callback_data.encode("utf-8")) <= 64:
            raise ValueError("callback_data 必须为 1-64 字节")
        if self.style == "link" and self.callback_data is None:
            raise ValueError("link 样式只允许用于 callback 按钮")
        if self.copy_text is not None and not 1 <= len(self.copy_text) <= 256:
            raise ValueError("copy_text 必须为 1-256 个字符")

    def to_html(self) -> str:
        attrs = []
        if self.style:
            attrs.append(f'style="{self.style}"')
        if self.callback_data is not None:
            attrs.extend(['type="callback_data"', f'data="{html.escape(self.callback_data, quote=True)}"'])
        elif self.url is not None:
            attrs.extend(['type="url"', f'url="{html.escape(self.url, quote=True)}"'])
        elif self.copy_text is not None:
            attrs.extend(['type="copy_text"', f'text="{html.escape(self.copy_text, quote=True)}"'])
        elif self.disabled:
            attrs.append('type="disabled"')
        elif self.web_app_url is not None:
            attrs.extend(['type="web_app"', f'url="{html.escape(self.web_app_url, quote=True)}"'])
        elif self.login_url is not None:
            attrs.extend(['type="login_url"', f'url="{html.escape(self.login_url, quote=True)}"'])
        elif self.switch_inline_query is not None:
            attrs.extend(['type="switch_inline_query"', f'query="{html.escape(self.switch_inline_query, quote=True)}"'])
        elif self.switch_inline_query_current_chat is not None:
            attrs.extend(['type="switch_inline_query_current_chat"', f'query="{html.escape(self.switch_inline_query_current_chat, quote=True)}"'])
        return f'<tg-button {" ".join(attrs)}>{html.escape(self.text)}</tg-button>'


def build_rich_html(text: str, rows: Iterable[Iterable[RichMessageButton]]) -> str:
    """Build rich HTML; each iterable becomes one native rich-button row."""
    parts = [text or ""]
    for row in rows:
        buttons = list(row)
        if not buttons:
            continue
        if len(buttons) > 8:
            raise ValueError("每行 RichMessageButton 最多 8 个")
        if not all(isinstance(button, RichMessageButton) for button in buttons):
            raise TypeError("按钮行必须全部由 RichMessageButton 组成")
        parts.append("<tg-button-row>" + "".join(button.to_html() for button in buttons) + "</tg-button-row>")
    return "\n".join(parts)


class TelegramRichMessageClient:
    """Small async Bot API transport for sendRichMessage and rich edits."""

    def __init__(self, token: str, *, session: aiohttp.ClientSession | None = None,
                 api_base: str = "https://api.telegram.org") -> None:
        if not token or ":" not in token:
            raise ValueError("请提供有效的 Telegram Bot Token")
        self._token = token
        self._base = api_base.rstrip("/")
        self._session = session
        self._owns_session = session is None

    async def __aenter__(self):
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35))
        return self

    async def __aexit__(self, *_exc):
        await self.close()

    async def close(self) -> None:
        if self._owns_session and self._session and not self._session.closed:
            await self._session.close()
        if self._owns_session:
            self._session = None

    async def call(self, method: str, payload: dict[str, Any]) -> Any:
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35))
        url = f"{self._base}/bot{self._token}/{method}"
        async with self._session.post(url, json=payload) as response:
            data = await response.json(content_type=None)
            if response.status >= 400 or not data.get("ok"):
                description = data.get("description", f"HTTP {response.status}")
                raise RuntimeError(f"Telegram Bot API {method} failed: {description}")
            return data.get("result")

    async def send_rich_message(self, chat_id: int | str, text: str,
                                rows: Iterable[Iterable[RichMessageButton]], **kwargs):
        rich_html = build_rich_html(text, rows)
        payload = {"chat_id": chat_id, "rich_message": {"html": rich_html}, **kwargs}
        return await self.call("sendRichMessage", payload)

    async def edit_rich_message(self, chat_id: int | str, message_id: int,
                                text: str, rows: Iterable[Iterable[RichMessageButton]], **kwargs):
        rich_html = build_rich_html(text, rows)
        payload = {
            "chat_id": chat_id, "message_id": message_id,
            "rich_message": {"html": rich_html}, **kwargs,
        }
        return await self.call("editMessageText", payload)
