# 项目由小辞t.me/APL520与Claude共同开发支持二改
from __future__ import annotations

import asyncio

from telethon.extensions import html as tg_html
from telethon.tl import types

from custom_emoji import custom_emoji_html
from rich_text import install_rich_text_boundary
from tests.test_rich_text_quote import RecordingBot

ID_BLUE = "6084531480770393634"
ID_CHECK = "6086758021881406197"
ID_WARN = "6087015947552433468"


def test_mapped_emoji_is_wrapped_with_original_fallback():
    out = custom_emoji_html("完成 ✅")
    assert out == f'完成 <tg-emoji emoji-id="{ID_CHECK}">✅</tg-emoji>'


def test_variation_selector_form_matches_mapping():
    # Source text carries FE0F ("⚠️"); the mapping key does not.
    out = custom_emoji_html("⚠️ 注意")
    assert out == f'<tg-emoji emoji-id="{ID_WARN}">⚠️</tg-emoji> 注意'


def test_unmapped_emoji_gets_fallback_custom_emoji():
    out = custom_emoji_html("📱 手机")
    assert out.endswith(" 手机")
    assert out.startswith("<tg-emoji emoji-id=\"")
    assert out.endswith('">📱</tg-emoji> 手机')


def test_tag_attributes_are_never_changed():
    src = '<a href="https://x.y/✅">链接 ✅</a>'
    out = custom_emoji_html(src)
    assert out.startswith('<a href="https://x.y/✅">')
    assert f'<tg-emoji emoji-id="{ID_CHECK}">✅</tg-emoji>' in out


def test_code_and_pre_content_is_left_alone():
    assert custom_emoji_html("<code>✅</code>") == "<code>✅</code>"
    assert custom_emoji_html("<pre>✅</pre>") == "<pre>✅</pre>"


def test_existing_custom_emoji_is_not_wrapped_twice():
    src = f'<tg-emoji emoji-id="{ID_BLUE}">🔵</tg-emoji> ✅'
    out = custom_emoji_html(src)
    assert out.count("<tg-emoji") == 2
    assert out.startswith(f'<tg-emoji emoji-id="{ID_BLUE}">🔵</tg-emoji>')


def test_output_parses_as_custom_emoji_entities():
    _, entities = tg_html.parse(custom_emoji_html("<b>状态</b> ✅ 🔵"))
    custom = [e for e in entities if isinstance(e, types.MessageEntityCustomEmoji)]
    assert [e.document_id for e in custom] == [int(ID_CHECK), int(ID_BLUE)]


def test_send_message_is_converted_but_buttons_are_not():
    bot = RecordingBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_message(1, "保存成功 ✅"))
    _, args, _ = bot.calls[0]
    assert f'<tg-emoji emoji-id="{ID_CHECK}">✅</tg-emoji>' in args[1]
    assert "<blockquote>" in args[1]


def test_edit_and_caption_are_converted():
    bot = RecordingBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.edit_message(1, 2, "更新 ✅"))
    asyncio.run(bot.send_file(1, b"x", caption="说明 ✅"))
    assert f'emoji-id="{ID_CHECK}"' in bot.calls[0][1][2]
    assert f'emoji-id="{ID_CHECK}"' in bot.calls[1][1][2]


def test_plain_text_sends_are_not_converted():
    bot = RecordingBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_message(1, "纯文本 ✅", parse_mode=None))
    assert bot.calls[0][1][1] == "纯文本 ✅"


def test_button_leading_emoji_moves_to_icon():
    from telethon.tl.custom import Button

    install_rich_text_boundary(RecordingBot())
    button = Button.inline("⬅️ 上一页", b"prev")
    assert button.text == "上一页"
    assert button.style.icon == int("6084765861430699172")


def test_button_explicit_icon_is_kept():
    from telethon.tl.custom import Button

    install_rich_text_boundary(RecordingBot())
    button = Button.inline("✅ 保存", b"save", icon=5877629862306385808)
    assert button.style.icon == 5877629862306385808
    assert button.text == "✅ 保存"


def test_emoji_only_button_label_is_unchanged():
    from telethon.tl.custom import Button

    install_rich_text_boundary(RecordingBot())
    button = Button.inline("📱", b"phone")
    assert button.text == "📱"


def test_unmapped_message_emoji_gets_stable_fallback_icon():
    from custom_emoji import custom_emoji_id

    first = custom_emoji_id("📱")
    assert first is not None
    assert custom_emoji_id("📱") == first
    assert custom_emoji_id("←") is None  # text-style arrow, not an emoji


def test_plain_text_send_gets_custom_emoji_entities_with_utf16_offsets():
    bot = RecordingBot()
    install_rich_text_boundary(bot)
    asyncio.run(bot.send_message(1, "😀 ✅ 完成", parse_mode=None))
    _, args, kwargs = bot.calls[0]
    assert args[1] == "😀 ✅ 完成"  # text is untouched
    entities = kwargs["formatting_entities"]
    assert len(entities) == 2  # unmapped 😀 gets a fallback icon, ✅ its own
    # "😀 " is 3 UTF-16 units (emoji = 2 units); ✅ is 1 unit.
    assert (entities[0].offset, entities[0].length) == (0, 2)
    assert (entities[1].offset, entities[1].length) == (3, 1)
    assert entities[1].document_id == int(ID_CHECK)


def test_plain_text_with_existing_entities_keeps_them():
    from telethon.tl import types as tl_types

    bot = RecordingBot()
    install_rich_text_boundary(bot)
    existing = [tl_types.MessageEntityBold(0, 2)]
    asyncio.run(bot.send_message(1, "粗 ✅", formatting_entities=existing))
    entities = bot.calls[0][2]["formatting_entities"]
    assert entities[0] is existing[0]
    assert isinstance(entities[1], tl_types.MessageEntityCustomEmoji)
