# 项目由小辞t.me/APL520与Claude共同开发支持二改
from __future__ import annotations

import asyncio
from unittest import mock

from handlers import bot_handlers
import rich_messages
from rich_messages import RichMessageButton


def _classic_callbacks(rows):
    return [button.data for row in rows for button in row if hasattr(button, "data")]


def test_rich_main_menu_callbacks_match_classic_menu():
    with mock.patch.object(bot_handlers.DataManager, "is_admin", return_value=False), \
         mock.patch.object(bot_handlers.DataManager, "get_user_language", return_value="zh"):
        classic = bot_handlers.main_menu_buttons(1)
        rich = bot_handlers.main_menu_rich_rows(1, "zh")
    classic_data = [button.data.decode() for row in classic for button in row if hasattr(button, "data")]
    rich_data = [button.callback_data for row in rich for button in row]
    assert sorted(classic_data) == sorted(rich_data)


def test_rich_main_menu_adds_admin_row_for_admins():
    with mock.patch.object(bot_handlers.DataManager, "is_admin", return_value=True), \
         mock.patch.object(bot_handlers.DataManager, "get_user_language", return_value="zh"):
        rows = bot_handlers.main_menu_rich_rows(1, "zh")
    assert rows[-1][0].callback_data == "admin_panel"


def test_rich_button_label_uses_custom_emoji():
    button = RichMessageButton("📱 添加账号", callback_data="add_account")
    html_out = button.to_html()
    assert '<tg-emoji emoji-id="' in html_out
    assert ">📱</tg-emoji> 添加账号</tg-button>" in html_out


def test_rich_button_label_is_html_escaped_before_emoji():
    button = RichMessageButton("<b>✅</b>", callback_data="x")
    html_out = button.to_html()
    assert "&lt;b&gt;" in html_out
    assert "<b>" not in html_out


def test_send_rich_main_menu_returns_deletable_ref(monkeypatch):
    monkeypatch.setattr(bot_handlers.app_settings, "BOT_TOKEN", "123:abc")
    sent = {}

    class FakeClient:
        def __init__(self, token):
            sent["token"] = token

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def send_rich_message(self, chat_id, text, rows, **kwargs):
            sent["chat_id"] = chat_id
            sent["text"] = text
            return {"message_id": 42}

        async def call(self, method, payload):
            sent["deleted"] = (method, payload)
            return True

    monkeypatch.setattr(bot_handlers, "TelegramRichMessageClient", FakeClient)
    monkeypatch.setattr(rich_messages, "TelegramRichMessageClient", FakeClient)
    with mock.patch.object(bot_handlers.DataManager, "is_admin", return_value=False):
        ref = asyncio.run(bot_handlers._send_rich_main_menu(7, "<b>主菜单</b> ✅", 7, "zh"))
    assert ref is not None and ref.id == 42
    assert sent["chat_id"] == 7
    assert 'emoji-id="' in sent["text"]
    asyncio.run(ref.delete())
    assert sent["deleted"] == ("deleteMessage", {"chat_id": 7, "message_id": 42})


def test_send_rich_main_menu_falls_back_when_api_fails(monkeypatch):
    monkeypatch.setattr(bot_handlers.app_settings, "BOT_TOKEN", "123:abc")

    class BrokenClient:
        def __init__(self, token):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def send_rich_message(self, *args, **kwargs):
            raise RuntimeError("Bot API 10.3 unsupported")

    monkeypatch.setattr(bot_handlers, "TelegramRichMessageClient", BrokenClient)
    with mock.patch.object(bot_handlers.DataManager, "is_admin", return_value=False):
        assert asyncio.run(bot_handlers._send_rich_main_menu(7, "x", 7, "zh")) is None


def test_send_rich_main_menu_skipped_without_token(monkeypatch):
    monkeypatch.setattr(bot_handlers.app_settings, "BOT_TOKEN", "")
    assert asyncio.run(bot_handlers._send_rich_main_menu(7, "x", 7, "zh")) is None
