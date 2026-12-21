# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。

import pytest
from rich_messages import RichMessageButton, build_rich_html


def test_callback_button_renders_as_rich_button():
    button = RichMessageButton("主页", callback_data="back_to_main", style="primary")
    html = build_rich_html("菜单", [[button]])
    assert '<tg-button-row>' in html
    assert 'type="callback_data"' in html
    assert 'data="back_to_main"' in html


def test_escapes_button_text_and_attributes():
    button = RichMessageButton('<主页>', callback_data='a&"b')
    html = build_rich_html("菜单", [[button]])
    assert '&lt;主页&gt;' in html
    assert 'a&amp;&quot;b' in html


def test_rejects_multiple_actions():
    with pytest.raises(ValueError):
        RichMessageButton("错误", callback_data="x", url="https://example.com")


def test_rejects_more_than_eight_buttons_per_row():
    row = [RichMessageButton(str(i), callback_data=f"x{i}") for i in range(9)]
    with pytest.raises(ValueError):
        build_rich_html("菜单", [row])


def test_link_style_only_for_callback():
    with pytest.raises(ValueError):
        RichMessageButton("外链", url="https://example.com", style="link")
