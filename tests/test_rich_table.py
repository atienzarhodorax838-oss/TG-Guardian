# 项目由小辞t.me/APL520与Claude共同开发支持二改
import pytest

from rich_messages import MAX_TABLE_COLUMNS, rich_table


def test_table_structure_and_header_cells():
    html_out = rich_table(["账号", "状态"], [["+1", "✅ 在线"]])
    assert html_out.startswith("<table bordered striped>")
    assert "<th>账号</th><th>状态</th>" in html_out
    assert "<td>+1</td>" in html_out
    assert '<tg-emoji emoji-id="' in html_out


def test_cells_are_escaped():
    html_out = rich_table(["x"], [["<script>&"]])
    assert "&lt;script&gt;&amp;" in html_out
    assert "<script>" not in html_out


def test_short_rows_are_padded():
    html_out = rich_table(["a", "b", "c"], [["1"]])
    assert html_out.count("<td>") == 3


def test_too_many_columns_rejected():
    with pytest.raises(ValueError):
        rich_table([str(i) for i in range(MAX_TABLE_COLUMNS + 1)], [])


def test_too_many_cells_in_row_rejected():
    with pytest.raises(ValueError):
        rich_table(["a"], [["1", "2"]])


def test_caption_and_flags():
    html_out = rich_table(["a"], [], bordered=False, striped=False, compact=True, caption="说明")
    assert html_out.startswith("<table compact>")
    assert "<caption>说明</caption>" in html_out
