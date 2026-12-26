# 项目由小辞t.me/APL520与Claude共同开发支持二改
from __future__ import annotations

import asyncio

import pytest
from telethon.tl import types as tl
from telethon.tl.custom import Button

import rich_keyboards
from rich_keyboards import keyboard_rows, to_rich_rows
from rich_text import install_rich_text_boundary


class ClassicBot:
    """Stands in for the Telethon client; records calls that bypass rich messages."""

    def __init__(self):
        self.calls = []

    async def send_message(self, *args, **kwargs):
        self.calls.append(("send_message", args, kwargs))
        return "classic-send"

    async def edit_message(self, *args, **kwargs):
        self.calls.append(("edit_message", args, kwargs))
        return "classic-edit"

    async def send_file(self, *args, **kwargs):
        self.calls.append(("send_file", args, kwargs))
        return "classic-file"


class FakeRichClient:
    log = []
    fail = None
    not_modified = False

    def __init__(self, token):
        self.token = token

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return None

    async def send_rich_message(self, chat_id, text, rows):
        if self.fail:
            raise self.fail
        FakeRichClient.log.append(("send", chat_id, text, rows))
        return {"message_id": 42}

    async def edit_rich_message(self, chat_id, message_id, text, rows):
        if self.not_modified:
            raise RuntimeError("Bad Request: message is not modified")
        if self.fail:
            raise self.fail
        FakeRichClient.log.append(("edit", chat_id, message_id, text, rows))
        return {"ok": True}


@pytest.fixture
def rich_env(monkeypatch):
    monkeypatch.setattr(rich_keyboards.app_settings, "BOT_TOKEN", "123:abc")
    monkeypatch.setattr(rich_keyboards, "TelegramRichMessageClient", FakeRichClient)
    FakeRichClient.log = []
    FakeRichClient.fail = None
    FakeRichClient.not_modified = False
    rich_keyboards._remembered.clear()
    yield
    rich_keyboards._remembered.clear()


def test_flat_list_is_one_row_and_nested_list_is_rows():
    a, b = Button.inline("a", b"a"), Button.inline("b", b"b")
    assert keyboard_rows([a, b]) == [[a, b]]
    assert keyboard_rows([[a], [b]]) == [[a], [b]]
    assert keyboard_rows(None) == []


def test_callback_url_and_switch_buttons_convert():
    rows = to_rich_rows([
        [Button.inline("保存", b"save")],
        [Button.url("打开", "https://example.com")],
        [tl.KeyboardButtonSwitchInline("查找", "q", same_peer=False)],
    ])
    assert rows is not None
    assert rows[0][0].callback_data == "save"
    assert rows[1][0].url == "https://example.com"
    assert rows[2][0].switch_inline_query == "q"


def test_emoji_label_becomes_custom_emoji_inline():
    rows = to_rich_rows([[Button.inline("✅ 保存", b"save")]])
    html_out = rows[0][0].to_html()
    assert "<tg-emoji" in html_out
    assert ">✅</tg-emoji> 保存" in html_out


def test_icon_only_button_uses_icon_id():
    button = Button.inline("保存", b"save", icon=5877341274863832725)
    html_out = to_rich_rows([[button]])[0][0].to_html()
    assert 'emoji-id="5877341274863832725"' in html_out


def test_unsupported_button_is_not_converted():
    assert to_rich_rows([[tl.KeyboardButtonRequestPhone("手机")]]) is None


def test_keyboard_message_is_sent_as_rich_message(rich_env):
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    ref = asyncio.run(bot.send_message(7, "菜单 ✅", buttons=[[Button.inline("保存", b"save")]]))
    assert ref.id == 42 and ref.chat_id == 7
    assert FakeRichClient.log[0][0] == "send"
    assert FakeRichClient.log[0][1] == 7
    assert "菜单" in FakeRichClient.log[0][2]
    assert bot.calls == []  # Telethon path not used


def test_plain_message_without_buttons_stays_classic(rich_env):
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_message(7, "纯文字"))
    assert FakeRichClient.log == []
    assert bot.calls and bot.calls[0][0] == "send_message"


def test_failed_rich_send_falls_back_to_classic(rich_env):
    FakeRichClient.fail = RuntimeError("Bot API error")
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    result = asyncio.run(bot.send_message(7, "菜单", buttons=[[Button.inline("保存", b"save")]]))
    assert result == "classic-send"
    assert bot.calls[0][0] == "send_message"


def test_unsupported_keyboard_uses_classic(rich_env):
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_message(7, "菜单", buttons=[[tl.KeyboardButtonRequestPhone("手机")]]))
    assert FakeRichClient.log == []
    assert bot.calls[0][0] == "send_message"


def test_media_message_keeps_classic_send_file(rich_env):
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_file(7, b"x", caption="说明", buttons=[[Button.inline("保存", b"save")]]))
    assert FakeRichClient.log == []
    assert bot.calls[0][0] == "send_file"


def test_edit_of_rich_message_stays_rich_without_buttons(rich_env):
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    ref = asyncio.run(bot.send_message(7, "一", buttons=[[Button.inline("保存", b"save")]]))
    asyncio.run(bot.edit_message(7, ref.id, "二"))
    assert FakeRichClient.log[-1][0] == "edit"
    assert FakeRichClient.log[-1][2] == 42
    assert FakeRichClient.log[-1][4] == []  # buttons removed, message still rich


def test_edit_with_keyboard_is_rich(rich_env):
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.edit_message(7, 9, "新文本", buttons=[[Button.url("打开", "https://x.y")]]))
    kind, chat, message, text, rows = FakeRichClient.log[-1]
    assert (kind, chat, message) == ("edit", 7, 9)
    assert rows[0][0].url == "https://x.y"


def test_not_modified_edit_is_a_no_op(rich_env):
    FakeRichClient.not_modified = True
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    result = asyncio.run(bot.edit_message(7, 9, "同样", buttons=[[Button.inline("保存", b"save")]]))
    assert result is not None
    assert bot.calls == []  # no classic retry


def test_without_token_everything_stays_classic(monkeypatch):
    monkeypatch.setattr(rich_keyboards.app_settings, "BOT_TOKEN", "")
    bot = ClassicBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_message(7, "菜单", buttons=[[Button.inline("保存", b"save")]]))
    assert bot.calls[0][0] == "send_message"
