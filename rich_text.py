# 项目由小辞t.me/APL520与Claude共同开发支持二改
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

import html as html_module

from telethon import events
from telethon.tl.custom import Button
from telethon.tl.types import MessageEntityCustomEmoji

import rich_keyboards
from custom_emoji import custom_emoji_html, first_emoji, plain_custom_emoji_entities, split_button_label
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


# Button name -> position of its `icon` parameter (None when it is keyword-only).
_BUTTON_ICON_POSITION = {"inline": 3, "url": 3, "switch_inline": 4, "text": 1}


def _button_wrapper(func, icon_position: int):
    """Strip rich markup from a button label and move its first emoji to the button icon.

    Telegram button labels cannot hold custom emoji, but the button icon can.
    An icon the caller already passed is kept as it is.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args = list(args)
        fallback = None
        if args:
            label = strip_rich(args[0])
            if "icon" not in kwargs and len(args) <= icon_position:
                fallback = first_emoji(label)
                label, icon_id = split_button_label(label)
                if icon_id is not None:
                    kwargs["icon"] = int(icon_id)
            args[0] = label
        elif isinstance(kwargs.get("text"), str):
            label = strip_rich(kwargs["text"])
            if "icon" not in kwargs:
                fallback = first_emoji(label)
                label, icon_id = split_button_label(label)
                if icon_id is not None:
                    kwargs["icon"] = int(icon_id)
            kwargs["text"] = label
        button = func(*args, **kwargs)
        if fallback and "icon" in kwargs:
            try:
                button._emoji_fallback = fallback  # read back by rich_keyboards
            except AttributeError:
                pass
        return button

    wrapper._rich_text_wrapped = True
    return wrapper


def _is_plain(kwargs: dict) -> bool:
    """Plain-text sends: no parse mode, or entities already given."""
    if kwargs.get("formatting_entities") is not None:
        return True
    return "parse_mode" in kwargs and kwargs["parse_mode"] is None


def _plain_emoji_arg(args: tuple, kwargs: dict, index: int, name: str):
    """Add custom emoji entities to a plain-text message (text is sent as-is)."""
    if isinstance(kwargs.get(name), str):
        text = kwargs[name]
    elif len(args) > index and isinstance(args[index], str):
        text = args[index]
    else:
        return args, kwargs
    entities = plain_custom_emoji_entities(text)
    if entities:
        kwargs["formatting_entities"] = list(kwargs.get("formatting_entities") or []) + entities
    return args, kwargs


def _emoji_arg(args: tuple, kwargs: dict, index: int, name: str):
    if isinstance(kwargs.get(name), str):
        kwargs[name] = custom_emoji_html(kwargs[name])
    elif len(args) > index and isinstance(args[index], str):
        args = list(args)
        args[index] = custom_emoji_html(args[index])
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


def _arg(args: tuple, kwargs: dict, index: int, name: str):
    if name in kwargs:
        return kwargs[name]
    return args[index] if len(args) > index else None


def _plain_html(text: str, plain: bool) -> str:
    """HTML for a rich message; plain text is escaped first."""
    return custom_emoji_html(html_module.escape(text)) if plain else text


def _rich_kwargs_ok(kwargs: dict, allowed: set) -> bool:
    if set(kwargs) - allowed - {"formatting_entities"}:
        return False
    if kwargs.get("parse_mode", "html") not in ("html", None):
        return False
    entities = kwargs.get("formatting_entities")
    # Only the custom emoji entities added above are allowed; they are re-rendered anyway.
    return not entities or all(isinstance(e, MessageEntityCustomEmoji) for e in entities)


async def _route_send(args: tuple, kwargs: dict, plain: bool):
    """Send a keyboard message as a rich message, or return None to use Telethon."""
    buttons = kwargs.get("buttons")
    text = _arg(args, kwargs, 1, "message")
    if buttons is None or not isinstance(text, str) or len(args) > 2:
        return None
    if not _rich_kwargs_ok(kwargs, rich_keyboards.SUPPORTED_KWARGS):
        return None
    return await rich_keyboards.send(_arg(args, kwargs, 0, "entity"), _plain_html(text, plain), buttons)


async def _route_edit(args: tuple, kwargs: dict, plain: bool):
    """Edit as a rich message when the message is one (or gets buttons); else None."""
    text = _arg(args, kwargs, 2, "text")
    if not isinstance(text, str) or len(args) > 3:
        return None
    if not _rich_kwargs_ok(kwargs, rich_keyboards.SUPPORTED_KWARGS | {"text", "message", "entity"}):
        return None
    return await rich_keyboards.edit(
        _arg(args, kwargs, 0, "entity"), _arg(args, kwargs, 1, "message"),
        _plain_html(text, plain), kwargs.get("buttons"),
    )


def _install_rich_message_wrappers(bot) -> None:
    if not all(hasattr(bot, name) for name in ("send_message", "edit_message", "send_file")):
        return  # not a Telethon client (for example, a test double)
    send_message = bot.send_message
    edit_message = bot.edit_message
    send_file = bot.send_file

    async def rich_send_message(*args, **kwargs):
        plain = False
        if _is_rich(kwargs):
            # send_message(entity, message, ...)
            args, kwargs = _quote_arg(args, kwargs, 1, "message")
            args, kwargs = _emoji_arg(args, kwargs, 1, "message")
        elif _is_plain(kwargs):
            plain = True
            args, kwargs = _plain_emoji_arg(args, kwargs, 1, "message")
        routed = await _route_send(args, kwargs, plain)
        if routed is not None:
            return routed
        return await send_message(*args, **kwargs)

    async def rich_edit_message(*args, **kwargs):
        plain = False
        if _is_rich(kwargs):
            # edit_message(entity, message_or_id, text, ...); a str in `message` is the text when `text` is absent.
            has_text = kwargs.get("text") is not None or (len(args) > 2 and args[2] is not None)
            index, name = (2, "text") if has_text else (1, "message")
            args, kwargs = _quote_arg(args, kwargs, index, name)
            args, kwargs = _emoji_arg(args, kwargs, index, name)
        elif _is_plain(kwargs):
            plain = True
            has_text = kwargs.get("text") is not None or (len(args) > 2 and args[2] is not None)
            index, name = (2, "text") if has_text else (1, "message")
            args, kwargs = _plain_emoji_arg(args, kwargs, index, name)
        routed = await _route_edit(args, kwargs, plain)
        if routed is not None:
            return routed
        return await edit_message(*args, **kwargs)

    def rich_send_file(*args, **kwargs):
        if _is_rich(kwargs) and isinstance(kwargs.get("caption"), str):
            kwargs["caption"] = custom_emoji_html(quote_rich_text(kwargs["caption"]))
        elif _is_plain(kwargs):
            args, kwargs = _plain_emoji_arg(args, kwargs, 99, "caption")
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

    for name, icon_position in _BUTTON_ICON_POSITION.items():
        original = getattr(Button, name, None)
        if original is None or getattr(original, "_rich_text_wrapped", False):
            continue
        method = original.__func__ if isinstance(original, classmethod) else getattr(original, "__func__", original)
        wrapped = _button_wrapper(method, icon_position)
        setattr(Button, name, staticmethod(wrapped))
