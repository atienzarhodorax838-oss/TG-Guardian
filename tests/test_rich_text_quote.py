# 项目由小辞t.me/APL520与Claude共同开发支持二改
from __future__ import annotations

import asyncio

from telethon.extensions import html as tg_html
from telethon.tl import types

from rich_text import bold_html, install_rich_text_boundary, quote_rich_text


class RecordingBot:
    """Stands in for TelegramClient: records what would be sent."""

    def __init__(self):
        self.calls = []

    async def send_message(self, entity, message="", *args, **kwargs):
        self.calls.append(("send_message", (entity, message), kwargs))

    async def edit_message(self, entity, message=None, text=None, **kwargs):
        self.calls.append(("edit_message", (entity, message, text), kwargs))

    async def send_file(self, entity, file, *, caption=None, **kwargs):
        self.calls.append(("send_file", (entity, file, caption), kwargs))


def _installed():
    bot = RecordingBot()
    install_rich_text_boundary(bot)
    return bot


def test_every_line_is_quoted_and_bold():
    out = quote_rich_text("标题\n\n第一行：值")
    assert out == "<blockquote><b>标题</b></blockquote>\n\n<blockquote><b>第一行：值</b></blockquote>"


def test_existing_quote_is_kept_and_only_bolded():
    out = quote_rich_text("<b>A</b>\n<blockquote>引用 <code>x</code></blockquote>")
    assert out.count("<blockquote>") == 2
    assert "<blockquote><b>引用</b> <code>x</code></blockquote>" in out


def test_code_and_existing_bold_are_not_wrapped_again():
    assert bold_html("<b>x</b> <code>y</code>") == "<b>x</b> <code>y</code>"


def test_output_parses_as_telegram_html_with_quote_and_bold_entities():
    _, entities = tg_html.parse(quote_rich_text("标题\n<code>+1</code> 正文"))
    kinds = {type(e) for e in entities}
    assert types.MessageEntityBlockquote in kinds
    assert types.MessageEntityBold in kinds


def test_send_message_quotes_html_text():
    bot = _installed()
    asyncio.run(bot.send_message(1, "<b>提示</b>\n正文"))
    _, args, kwargs = bot.calls[0]
    assert args[1] == "<blockquote><b>提示</b></blockquote>\n<blockquote><b>正文</b></blockquote>"


def test_plain_text_and_entity_sends_are_left_alone():
    bot = _installed()
    asyncio.run(bot.send_message(1, "a < b", parse_mode=None))
    asyncio.run(bot.send_message(1, "plain", formatting_entities=[]))
    assert bot.calls[0][1][1] == "a < b"
    assert bot.calls[1][1][1] == "plain"


def test_edit_message_quotes_text_argument_and_str_message():
    bot = _installed()
    asyncio.run(bot.edit_message(1, 2, "新内容"))
    asyncio.run(bot.edit_message(1, "只有内容"))
    assert bot.calls[0][1][2] == "<blockquote><b>新内容</b></blockquote>"
    assert bot.calls[1][1][1] == "<blockquote><b>只有内容</b></blockquote>"


def test_send_file_caption_is_quoted():
    bot = _installed()
    asyncio.run(bot.send_file(1, b"x", caption="说明"))
    assert bot.calls[0][1][2] == "<blockquote><b>说明</b></blockquote>"
