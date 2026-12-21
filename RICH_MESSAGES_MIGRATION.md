<!--
作者：小辞
官方开源发布地址：https://t.me/APL313/2998
作者主页/项目发布与联系：
https://t.me/APL313
https://t.me/APL520
项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。
-->

# Rich Messages / RichMessageButton 接入说明

本项目原有主机器人和业务事件处理以 Telethon 1.44.0（MTProto）为核心。Telegram 的 `RichMessageButton` 是 Bot API 10.3 的 `RichMessage` 内部按钮，必须通过 Bot API `sendRichMessage` 发送，不能作为 `telethon.tl.custom.Button.inline()` 的替代参数直接使用。

本次加入 `rich_messages.py`，提供：

- `RichMessageButton`：callback、URL、复制文本、禁用、Web App、Login URL、inline query 按钮定义。
- `build_rich_html()`：把按钮行编译成 Telegram 官方 `<tg-button-row>` / `<tg-button>` 富消息 HTML。
- `TelegramRichMessageClient`：通过 Bot API 10.3+ 的 `sendRichMessage` 与 `editMessageText` 发送/编辑富消息。
- `tests/test_rich_messages.py`：覆盖按钮约束、HTML 转义和每行最多 8 个按钮。

## 最小示例

```python
from rich_messages import RichMessageButton, TelegramRichMessageClient

async def send_menu(bot_token: str, chat_id: int):
    async with TelegramRichMessageClient(bot_token) as client:
        return await client.send_rich_message(
            chat_id,
            "<b>主菜单</b>\n请选择功能：",
            [
                [
                    RichMessageButton("添加账号", callback_data="add_account", style="primary"),
                    RichMessageButton("账号列表", callback_data="list_accounts", style="success"),
                ],
                [RichMessageButton("项目说明", url="https://example.com", style="link")],
            ],
        )
```

## 重要：当前迁移状态

这次交付的是 Bot API Rich Messages 传输层与按钮构建层，不是整个项目菜单的完整切换版本。原有 Telethon 菜单仍由 MTProto 发出；现有 139 处 `Button.inline` 和 Telethon `CallbackQuery` / `NewMessage` 事件处理器尚未全部迁移。不能只把按钮对象替换掉：还需要把 Bot API `getUpdates`/webhook 的 callback_query 接入现有业务处理器，并将菜单发送、编辑、消息 ID 管理统一切换到 Bot API。

为避免机器人在生产环境出现“按钮显示但点击无响应”或菜单发出失败，本版本不会擅自启用半成品全局切换。账号登录、Telethon Session、托管账号和原菜单逻辑保持原状。

## 安全配置

请在部署目录自行创建 `config.py`，从 `config.example.py` 复制并填入自己的 `API_ID`、`API_HASH`、`BOT_TOKEN` 和管理员 ID。不要把 `config.py`、`.session`、`.session-journal`、用户数据或日志提交/转发给他人。原上传包包含凭据与 Session 文件，建议在 Telegram 侧轮换 Bot Token，并注销/重新授权曾暴露的 Session。
