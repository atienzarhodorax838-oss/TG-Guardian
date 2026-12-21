# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, patch

import pytest
from telethon.extensions import html as tg_html
from telethon.tl import types

from handlers import admin_handlers
from handlers.handler_utils import clear_state
from localization import t


def run(awaitable):
    return asyncio.run(awaitable)


@pytest.fixture(autouse=True)
def _cleanup():
    admin_handlers.user_accounts.clear()
    yield
    admin_handlers.user_accounts.clear()


def render(handler_bot, event_factory, data=b"admin_user_stats_0", language="zh", user_ids=(101, 102, 103)):
    run(admin_handlers.setup_admin_handlers(handler_bot, None))
    admin_handlers.user_accounts[101] = {
        "+1": {"runtime_status": "online", "anti_login": True},
        "+2": {"runtime_status": "offline"},
    }
    profiles = {
        101: {"display_name": "Alice <b>&</b>", "username": "alice_1"},
        102: {"display_name": None, "username": None},
    }
    event = event_factory(data=data)
    with patch("handlers.admin_handlers.DataManager.is_admin", return_value=True), patch(
        "handlers.admin_handlers.DataManager.get_user_language", return_value=language
    ), patch("handlers.admin_handlers._all_known_user_ids", return_value=list(user_ids)), patch(
        "handlers.admin_handlers.AccountManager.hosted_account_phones",
        side_effect=lambda uid: {"1", "2"} if uid == 101 else set(),
    ), patch(
        "handlers.admin_handlers._get_user_display_name", new=AsyncMock(return_value=None)
    ), patch(
        "handlers.admin_handlers.UserProfileCache.get_profile", side_effect=lambda uid: profiles.get(uid)
    ), patch("handlers.admin_handlers.edit_or_respond", new=AsyncMock()) as edit:
        run(handler_bot.find("admin_user_stats")(event))
    return edit


def test_user_stats_is_html_rich_text_with_real_entities(handler_bot, event_factory):
    edit = render(handler_bot, event_factory)
    text = edit.await_args.args[1]
    assert edit.await_args.kwargs["parse_mode"] == "html"
    assert "<pre>" not in text

    plain, entities = tg_html.parse(text)
    kinds = {type(entity) for entity in entities}
    assert {types.MessageEntityBold, types.MessageEntityCode,
            types.MessageEntityTextUrl, types.MessageEntityBlockquote} <= kinds
    assert len(entities) < 100  # Telegram's per-message entity limit
    assert len(text) < 4096

    # Hostile display names are shown literally, never interpreted as markup.
    assert "Alice <b>&</b>" in plain
    assert "@alice_1" in plain
    assert "用户总数 3" in plain and "托管账号 2" in plain
    # Sorted by hosted accounts: the user with accounts is listed first.
    assert plain.index("101") < plain.index("102")


def test_user_stats_english_and_pagination(handler_bot, event_factory):
    edit = render(
        handler_bot, event_factory, data=b"admin_user_stats_1", language="en",
        user_ids=range(1000, 1025),
    )
    plain, _ = tg_html.parse(edit.await_args.args[1])
    assert "User statistics" in plain
    assert "Page 2/3" in plain
    labels = [button.text for row in edit.await_args.kwargs["buttons"] for button in row]
    assert t("en", "common.previous") in labels and t("en", "common.next") in labels


def test_user_stats_requires_admin(handler_bot, event_factory):
    run(admin_handlers.setup_admin_handlers(handler_bot, None))
    event = event_factory(data=b"admin_user_stats_0")
    with patch("handlers.admin_handlers.DataManager.is_admin", return_value=False), patch(
        "handlers.admin_handlers.edit_or_respond", new=AsyncMock()
    ) as edit:
        run(handler_bot.find("admin_user_stats")(event))
    edit.assert_not_awaited()
    assert event.answer.await_args.kwargs == {"alert": True}


def test_catalog_templates_escape_dynamic_values():
    text = t("en", "protection.detail", phone="+1<2>&", status="<i>x</i>")
    assert "&lt;2&gt;&amp;" in text and "&lt;i&gt;" in text
    plain, entities = tg_html.parse(text)
    assert "+1<2>&" in plain and "<i>x</i>" in plain
    assert not any(isinstance(e, types.MessageEntityItalic) for e in entities)


def test_every_catalog_message_is_valid_balanced_rich_text():
    import re
    import localization as loc

    for language, catalog in loc.CATALOGS.items():
        for key, template in catalog.items():
            values = {name: "x" for name in loc._fields(template)}
            rendered = loc.t(language, key, **values)
            stack = []
            for closing, name in re.findall(r"<(/?)(\w+)", rendered):
                if closing:
                    assert stack and stack.pop() == name, (language, key)
                else:
                    stack.append(name)
            assert not stack, (language, key)
            tg_html.parse(rendered)


def test_multiline_messages_are_rich_and_keep_leading_symbol():
    import localization as loc

    text = loc.t("zh", "account.qr.success", phone="+1", time="t", status="s") \
        if "status" in loc._fields(loc.ZH["account.qr.success"]) else loc.t("zh", "account.qr.success", phone="+1", time="t")
    assert text.startswith("✅")  # callers branch on the first character
    assert "<b>" in text and "<code>+1</code>" in text


def test_rich_text_boundary_strips_markup_from_alerts_and_buttons():
    from telethon.tl.custom import Button

    from rich_text import install_rich_text_boundary

    class Bot:
        pass

    install_rich_text_boundary(Bot())
    assert Button.inline("<b>📱 <code>+1</code></b>", b"x").text == "📱 +1"
