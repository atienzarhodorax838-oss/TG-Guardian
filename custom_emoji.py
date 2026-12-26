# 项目由小辞t.me/APL520与Claude共同开发支持二改
"""Premium custom emoji substitution for outgoing HTML messages.

Normal emoji in message text are wrapped as
``<tg-emoji emoji-id="...">emoji</tg-emoji>``. The original emoji is kept as
the entity's fallback text, so viewers without the custom emoji still see the
same character.

Button labels and callback alerts are plain text in Telegram and cannot carry
custom emoji, so they are never changed here.

Mapping source: ``emoji_ids_SossBlue1_by_soss.json`` (183 entries, 90 distinct
emoji; the 94 entries for the blue-circle placeholder collapse to one id).
Emoji missing from this table are left as normal emoji.
"""

from __future__ import annotations

import re
import zlib

from telethon.tl.types import MessageEntityCustomEmoji

# Normal emoji (variation selector FE0F removed) -> custom emoji document_id.
_EMOJI_IDS = {
    "🔵": "6084531480770393634",
    "🔍": "6087168629344839720",
    "🔥": "6086742383905481017",
    "📢": "6086674166939920832",
    "👥": "6084730556799526409",
    "🤖": "6086889563844780836",
    "🎬": "6084738038632556029",
    "🖼": "6084668747925169571",
    "🎧": "6086662884060831971",
    "📄": "6084588767044184667",
    "💬": "6084691893503927666",
    "🔗": "6084380705943462944",
    "👋": "6084433542631138747",
    "📁": "6084638816298083821",
    "👤": "6084400604526946436",
    "💰": "6084814763928331339",
    "💸": "6084576573632029930",
    "💵": "6084441063118873128",
    "💳": "6086978800380289855",
    "🏦": "6087067933836583735",
    "🪙": "6084761570758369279",
    "🧾": "6084442480458081600",
    "📋": "6086624757636147808",
    "📒": "6084737785229484683",
    "🛒": "6084473911028753605",
    "🧑‍💼": "6084452887163838374",
    "🎁": "6084856755823584379",
    "🏆": "6087141459381725416",
    "🏅": "6087157715832939008",
    "🥇": "6084853951209939211",
    "🥈": "6084418974102069118",
    "🥉": "6084656030527005894",
    "👑": "6084611186773469501",
    "💎": "6084806461756548785",
    "⭐": "6086926620822611548",
    "🎉": "6087081106501282181",
    "🌱": "6084618251994670844",
    "📡": "6087014066356757100",
    "📣": "6084538687725511217",
    "🔝": "6084740589843129360",
    "🔻": "6087049590031262338",
    "🏷": "6084805388014723993",
    "🎯": "6086925779009021322",
    "📊": "6086902581890656541",
    "💹": "6084456640965255629",
    "📈": "6087094343590486758",
    "👁": "6087070089910167217",
    "📶": "6087084851712762005",
    "🔙": "6084421409348526504",
    "🏠": "6084833661784434549",
    "⬅": "6084765861430699172",
    "➡": "6084652392689705582",
    "⬆": "6084862614158975005",
    "⬇": "6084464651079263071",
    "➕": "6084811083141358108",
    "🔄": "6084835809268081328",
    "🔁": "6084654492928712825",
    "✏": "6084816516274986867",
    "📝": "6084436098136679020",
    "🗑": "6084692335885558880",
    "📤": "6086643651197283190",
    "📌": "6084433014350162539",
    "📎": "6086938238709146425",
    "▶": "6084483609064906757",
    "⏸": "6084559063050362915",
    "🛑": "6084798760880185969",
    "⏩": "6084460446306279439",
    "✅": "6086758021881406197",
    "❌": "6084772565874647539",
    "⚠": "6087015947552433468",
    "🚨": "6084624148984767640",
    "⛔": "6084381156915028423",
    "⏳": "6084785184488563571",
    "📜": "6087019959051886475",
    "🔔": "6084640388256113581",
    "🔘": "6087001963138917132",
    "⚪": "6084422328471527156",
    "☑": "6086800550647572083",
    "🟢": "6084728658423980684",
    "🔸": "6084769482088129659",
    "🛠": "6084653930287997981",
    "🎨": "6087158467452216138",
    "✨": "6087162805369184831",
    "🧩": "6084620897694523433",
    "👩‍💻": "6086950303272280599",
    "🙋‍♂": "6084720901713044696",
    "📬": "6084410732059830500",
    "📨": "6084715567363662483",
    "💡": "6084381002296207290",
    "❤": "6084715047672619615",
}

_FALLBACK_POOL = (
    "6084531480770393634",
    "6086657837474259886",
    "6084564083867133439",
    "6084598735663277127",
    "6084578360338423736",
    "6084450211399214801",
    "6087076652620195089",
    "6086621957317469189",
    "6084707278076781655",
    "6084607128029374010",
    "6084751314376467205",
    "6084632708854589527",
    "6087173942219384360",
    "6086858064554631353",
    "6084918779446306542",
    "6084801067277624433",
    "6084605268308534194",
    "6084898447071127039",
    "6084782053457405737",
    "6087028364302887176",
    "6084827378247280832",
    "6087016501603214074",
    "6086706151561374009",
    "6086705271093075845",
    "6087008693352671018",
    "6084598928936804517",
    "6086868527094964014",
    "6084492924848973301",
    "6086849440260302600",
    "6086739746795561415",
    "6084559591331340777",
    "6084855849585484652",
    "6086979917071787136",
    "6086849302821350922",
    "6084377639336814788",
    "6084583948090877110",
    "6086782387230876182",
    "6087055160603847241",
    "6084475607540834892",
    "6086937684658364984",
    "6086690870067733965",
    "6084622989343597843",
    "6084529818618045004",
    "6084551070116226456",
    "6086711331291932268",
    "6086920612163363978",
    "6084618750210876713",
    "6087014418544075971",
    "6084827803449042501",
    "6086727377289750160",
    "6084447131907662867",
    "6087129725531071836",
    "6086893455085150376",
    "6084777848684421994",
    "6086954258937162023",
    "6086674862724621245",
    "6086803346671282707",
    "6084719789316515148",
    "6084758143374467980",
    "6084618140325521503",
    "6084403245931836060",
    "6086651493807563107",
    "6084737287013279493",
    "6087127539392718179",
    "6086646103623606082",
    "6086974831830508057",
    "6086619363157222419",
    "6084547883250491366",
    "6086893987661096445",
    "6084840598156615329",
    "6086733390243963034",
    "6084869932783248229",
    "6084699010264736466",
    "6087090276256458001",
    "6084841487214847242",
    "6084763744011822463",
    "6084825728979838617",
    "6084642729013289507",
    "6084562499024201913",
    "6084918775151338869",
    "6084607669195252001",
    "6087092183221937550",
    "6086947129291448890",
    "6084642265156821196",
    "6084878024501634200",
    "6084865362938046435",
    "6084421735766041018",
    "6084705895097312673",
    "6084625132532278257",
    "6087050891406352272",
    "6086882004702339755",
    "6084806131044066686",
    "6084478532413564231",
    "6084583106277287195",
)

_BASE = "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2190-\u21FF\u2300-\u23FF\u2B05-\u2B55\u3030\u303D\u3297\u3299\u00A9\u00AE\u2122\u2139]"
_EMOJI_RE = re.compile(
    rf"{_BASE}\uFE0F?(?:\u200D(?:{_BASE}|[\u2640\u2642\u2695])\uFE0F?)*"
)
_TAG_SPLIT_RE = re.compile(r"(<[^>]+>)")
_TAG_NAME_RE = re.compile(r"^</?\s*([a-zA-Z][\w-]*)")
# Text inside these elements is left alone: code/pre cannot hold other entities,
# and an existing custom emoji must not be wrapped twice.
_KEEP_TAGS = frozenset({"code", "pre", "tg-emoji"})


def custom_emoji_id(text: str) -> str | None:
    """Custom emoji document_id for one emoji sequence, or None to keep it as text.

    Mapped emoji use their own id. Other emoji fall back to a stable pick from
    the placeholder pool, so the same emoji always gets the same icon. Text-style
    symbols (arrows, check marks) without FE0F are not emoji and stay as they are.
    """
    key = text.replace("\uFE0F", "")
    if key in _EMOJI_IDS:
        return _EMOJI_IDS[key]
    if "\uFE0F" not in text and not any(ord(c) >= 0x1F000 for c in key):
        return None
    return _FALLBACK_POOL[zlib.crc32(key.encode("utf-8")) % len(_FALLBACK_POOL)]


def _replace(match: re.Match) -> str:
    text = match.group(0)
    emoji_id = custom_emoji_id(text)
    if emoji_id is None:
        return text
    return f'<tg-emoji emoji-id="{emoji_id}">{text}</tg-emoji>'


def custom_emoji_html(html_text: str) -> str:
    """Replace normal emoji in HTML text with custom emoji entities.

    Tags and their attributes are never modified.
    """
    if not html_text:
        return html_text
    out = []
    skip = 0  # depth inside elements whose text must stay unchanged
    for part in _TAG_SPLIT_RE.split(html_text):
        if not part:
            continue
        if part.startswith("<"):
            match = _TAG_NAME_RE.match(part)
            if match and match.group(1).lower() in _KEEP_TAGS:
                if part.startswith("</"):
                    skip = max(0, skip - 1)
                elif not part.endswith("/>"):
                    skip += 1
            out.append(part)
            continue
        out.append(part if skip else _EMOJI_RE.sub(_replace, part))
    return "".join(out)


def split_button_label(label: str) -> tuple[str, str | None]:
    """Move the first emoji of a button label into the button icon.

    Returns (label_without_emoji, icon_document_id). When the label has no
    emoji, or the emoji is the whole label, the label is returned unchanged.
    """
    match = _EMOJI_RE.search(label)
    if match is None:
        return label, None
    emoji_id = custom_emoji_id(match.group(0))
    if emoji_id is None:
        return label, None
    rest = " ".join((label[:match.start()] + label[match.end():]).split())
    if not rest:
        return label, None
    return rest, emoji_id


def plain_custom_emoji_entities(text: str) -> list[MessageEntityCustomEmoji]:
    """Custom emoji entities for a plain-text message.

    Offsets and lengths are in UTF-16 code units, as Telegram counts them.
    """
    entities = []
    for match in _EMOJI_RE.finditer(text):
        emoji_id = custom_emoji_id(match.group(0))
        if emoji_id is None:
            continue
        offset = len(text[:match.start()].encode("utf-16-le")) // 2
        length = len(match.group(0).encode("utf-16-le")) // 2
        entities.append(MessageEntityCustomEmoji(offset, length, int(emoji_id)))
    return entities


def first_emoji(text: str) -> str | None:
    """The first emoji sequence in text, exactly as written (or None)."""
    match = _EMOJI_RE.search(text)
    return match.group(0) if match else None
