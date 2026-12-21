# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。

"""Rich-text (HTML) boundary for the Bot.

All Bot messages are HTML, and every text message and caption is rendered as
rich text: each line is quoted (<blockquote>) and bold, while text already
inside a quote keeps its structure and is only bolded. Telegram never parses
markup in callback alerts or button labels, so those entry points get the
plain-text form.
"""

from __future__ import annotations

import functools
import re

from telethon import events
from telethon.tl.custom import Button

from localization import strip_rich

_TAG_SPLIT_RE = re.compile(r"(<[^>]+>)")
_TAG_NAME_RE = re.compile(r"^</?\s*([a-zA-Z][\w-]*)")
_QUOTE_RE = re.compile(r"<blockquote>(.*?)</blockquote>", re.S)
# Tags whose content must not be wrapped again (bold inside bold, code, custom emoji).
_NO_BOLD_TAGS = frozenset({"b", "strong", "code", "pre", "tg-emoji"})
_HTML_MODES = ((), "html", "HTML")


def bold_html(html_text: str) -> str:
    """Bold every visible text run in HTML; tags and attributes stay untouched."""
    if not html_text:
        return html_text
    out = []
    skip = 0  # depth inside tags whose text must not be wrapped
    for part in _TAG_SPLIT_RE.split(html_text):
        if not part:
            continue
        if part.startswith("<"):
            match = _TAG_NAME_RE.match(part)
            if match and match.group(1).lower() in _NO_BOLD_TAGS:
                if part.startswith("</"):
                    skip = max(0, skip - 1)
                elif not part.endswith("/>"):
                    skip += 1
            out.append(part)
            continue
        if skip or not part.strip():
            out.append(part)
            continue
        lead = part[: len(part) - len(part.lstrip())]
        trail = part[len(part.rstrip()):]
        out.append(f"{lead}<b>{part.strip()}</b>{trail}")
    # Merge bold runs that touch each other (for example "<b>账户</b><b>：</b>").
    return "".join(out).replace("</b><b>", "")


def _tags_balanced(fragment: str) -> bool:
    """True when every tag in the fragment is properly closed (so it can be split by line)."""
    stack = []
    for part in _TAG_SPLIT_RE.split(fragment):
        if not part.startswith("<"):
            continue
        match = _TAG_NAME_RE.match(part)
        if not match:
            continue
        name = match.group(1).lower()
        if part.startswith("</"):
            if not stack or stack[-1] != name:
                return False
            stack.pop()
        elif not part.endswith("/>"):
            stack.append(name)
    return not stack


def _quote_fragment(fragment: str) -> str:
    """Quote and bold each non-empty line of text that is not already in a quote."""
    if not fragment.strip():
        return fragment
    if not _tags_balanced(fragment):
        # Tags span lines: keep the fragment whole so the markup stays valid.
        return f"<blockquote>{bold_html(fragment.strip())}</blockquote>"
    lines = []
    for line in fragment.split("\n"):
        stripped = line.strip()
        lines.append(f"<blockquote>{bold_html(stripped)}</blockquote>" if stripped else "")
    return "\n".join(lines)


def quote_rich_text(html_text: str) -> str:
    """Rich-text layout: every line is a quote block and bold.

    Existing <blockquote> blocks are kept as they are (only bolded inside), so
    hand-written quotes are never nested.
    """
    if not html_text:
        return html_text
    out = []
    pos = 0
    for match in _QUOTE_RE.finditer(html_text):
        out.append(_quote_fragment(html_text[pos:match.start()]))
        out.append(f"<blockquote>{bold_html(match.group(1))}</blockquote>")
        pos = match.end()
    out.append(_quote_fragment(html_text[pos:]))
    return "".join(out)


def _is_rich(kwargs: dict) -> bool:
    """Only HTML messages are rich; plain-text or entity-based sends are left alone."""
    if kwargs.get("formatting_entities") is not None:
        return False
    return kwargs.get("parse_mode", ()) in _HTML_MODES


def _quote_arg(args: tuple, kwargs: dict, index: int, name: str):
    if isinstance(kwargs.get(name), str):
        kwargs[name] = quote_rich_text(kwargs[name])
    elif len(args) > index and isinstance(args[index], str):
        args = list(args)
        args[index] = quote_rich_text(args[index])
        args = tuple(args)
    return args, kwargs


def _strip_arg(func, position: int, name: str):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args = list(args)
        if name in kwargs:
            kwargs[name] = strip_rich(kwargs[name])
        elif len(args) > position:
            args[position] = strip_rich(args[position])
        return func(*args, **kwargs)

    wrapper._rich_text_wrapped = True
    return wrapper


def _install_rich_message_wrappers(bot) -> None:
    if not all(hasattr(bot, name) for name in ("send_message", "edit_message", "send_file")):
        return  # not a Telethon client (for example, a test double)
    send_message = bot.send_message
    edit_message = bot.edit_message
    send_file = bot.send_file

    def rich_send_message(*args, **kwargs):
        if _is_rich(kwargs):
            # send_message(entity, message, ...)
            args, kwargs = _quote_arg(args, kwargs, 1, "message")
        return send_message(*args, **kwargs)

    def rich_edit_message(*args, **kwargs):
        if _is_rich(kwargs):
            # edit_message(entity, message_or_id, text, ...); a str in `message` is the text when `text` is absent.
            has_text = kwargs.get("text") is not None or (len(args) > 2 and args[2] is not None)
            if has_text:
                args, kwargs = _quote_arg(args, kwargs, 2, "text")
            else:
                args, kwargs = _quote_arg(args, kwargs, 1, "message")
        return edit_message(*args, **kwargs)

    def rich_send_file(*args, **kwargs):
        if _is_rich(kwargs) and isinstance(kwargs.get("caption"), str):
            kwargs["caption"] = quote_rich_text(kwargs["caption"])
        return send_file(*args, **kwargs)

    bot.send_message = rich_send_message
    bot.edit_message = rich_edit_message
    bot.send_file = rich_send_file


def install_rich_text_boundary(bot) -> None:
    """Default to HTML rich text (quoted, bold) and plain-text callback alerts / button labels."""
    bot.parse_mode = "html"
    _install_rich_message_wrappers(bot)

    answer = events.CallbackQuery.Event.answer
    if not getattr(answer, "_rich_text_wrapped", False):
        events.CallbackQuery.Event.answer = _strip_arg(answer, 1, "message")

    for name in ("inline", "url", "switch_inline", "text"):
        original = getattr(Button, name, None)
        if original is None or getattr(original, "_rich_text_wrapped", False):
            continue
        method = original.__func__ if isinstance(original, classmethod) else getattr(original, "__func__", original)
        wrapped = _strip_arg(method, 0, "text")
        setattr(Button, name, staticmethod(wrapped))
