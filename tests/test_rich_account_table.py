# 项目由小辞t.me/APL520与Claude共同开发支持二改
from __future__ import annotations

import asyncio
from types import SimpleNamespace
from unittest import mock

from handlers import bot_handlers

ACCOUNTS = {
    "+15550001111": {"display_phone": "+1 555 000 1111", "last_reload": 0},
}


def _event():
    return SimpleNamespace(chat_id=7, message_id=99)


def test_account_list_is_edited_into_rich_table(monkeypatch):
    monkeypatch.setattr(bot_handlers.app_settings, "BOT_TOKEN", "123:abc")
    captured = {}

    class FakeClient:
        def __init__(self, token):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def edit_rich_message(self, chat_id, message_id, text, rows):
            captured.update(chat_id=chat_id, message_id=message_id, text=text, rows=rows)
            return {"ok": True}

    monkeypatch.setattr(bot_handlers, "TelegramRichMessageClient", FakeClient)
    with mock.patch.object(bot_handlers.AccountManager, "get_antilogin_status_icon", return_value="🟢"):
        ok = asyncio.run(bot_handlers._edit_rich_account_list(_event(), "zh", ACCOUNTS))
    assert ok is True
    assert (captured["chat_id"], captured["message_id"]) == (7, 99)
    assert "<table" in captured["text"] and "+1 555 000 1111" in captured["text"]
    assert '<tg-emoji emoji-id="' in captured["text"]
    assert captured["rows"][0][0].callback_data == "back_to_main"


def test_account_list_falls_back_when_api_fails(monkeypatch):
    monkeypatch.setattr(bot_handlers.app_settings, "BOT_TOKEN", "123:abc")

    class BrokenClient:
        def __init__(self, token):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def edit_rich_message(self, *args, **kwargs):
            raise RuntimeError("boom")

    monkeypatch.setattr(bot_handlers, "TelegramRichMessageClient", BrokenClient)
    with mock.patch.object(bot_handlers.AccountManager, "get_antilogin_status_icon", return_value="🟢"):
        assert asyncio.run(bot_handlers._edit_rich_account_list(_event(), "zh", ACCOUNTS)) is False


def test_account_list_skipped_without_token(monkeypatch):
    monkeypatch.setattr(bot_handlers.app_settings, "BOT_TOKEN", "")
    assert asyncio.run(bot_handlers._edit_rich_account_list(_event(), "zh", ACCOUNTS)) is False
