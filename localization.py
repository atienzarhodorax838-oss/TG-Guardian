# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




"""Small, dependency-free localization catalog for user-facing Bot text."""

from __future__ import annotations

from html import escape as _html_escape
from string import Formatter
from typing import Dict
import re


DEFAULT_LANGUAGE = "zh"
SUPPORTED_LANGUAGES = ("zh", "en")


ZH: Dict[str, str] = {
    "language.name": "简体中文",
    "language.menu": "切换语言",
    "language.choose": "请选择界面语言\nChoose a language",
    "language.saved": "语言已切换为简体中文",
    "language.save_failed": "语言保存失败，请重试。",
    "language.current": "当前语言：简体中文",
    "common.back": "返回",
    "common.previous": "⬅️ 上一页",
    "common.next": "下一页 ➡️",
    "common.no_access": "❌ 您没有使用权限",
    "common.starting": "⏳ 系统正在恢复托管账户，请稍后再试。",
    "common.user": "用户",
    "main.add_account": "添加账户",
    "main.login_unlock": "解限提醒",
    "main.more": "更多功能",
    "main.more_text": "更多功能\n\n请选择需要使用的功能：",
    "main.account_list": "账户列表",
    "main.hosting_tools": "托管工具",
    "main.vip_center": "公益中心",
    "main.transfer_account": "转让账户",
    "main.reload": "重新加载",
    "main.antilogin": "反登录设置",
    "main.support": "客服支持",
    "main.help": "帮助信息",
    "main.admin": "管理面板",
    "main.text": (
        "🛡️ 𝑨𝒏𝒕𝒊𝒍𝒐𝒈𝒊𝒏 · 反登录防护与账户托管\n\n"
        "欢迎使用 <b>AntiLogin</b>！这是一款面向 Telegram 账户的托管与安全管理机器人。\n"
        "您可以将自己的 Telegram 账户接入机器人，在一个面板中查看运行状态、管理授权设备，并使用账户维护工具。\n\n"
        "<b>🛡️ 核心功能</b>\n"
        "• <b>反登录监控：</b> 监测账户的新设备登录请求，并根据防护设置处理异常设备，降低未经授权登录的风险。\n"
        "• <b>多账户托管：</b> 集中添加和管理多个 Telegram 账户，查看在线状态与托管额度。\n"
        "• <b>账户维护：</b> 管理其他登录会话、获取登录验证码、查看和管理二级验证相关操作。\n"
        "• <b>自动运行：</b> 在账户连接正常且防护已开启时，持续执行相应的监控任务。\n"
        "• <b>辅助工具：</b> 提供账户清理、账户转让、运行状态刷新及登录解限提醒等功能。\n\n"
        "<b>📌 使用提示</b>\n"
        "<blockquote>首次使用可先点击「添加账户」，按照提示选择手机号登录、二维码登录，或上传受支持的 Session 文件。添加完成后，前往「反登录设置」开启需要的账户防护。</blockquote>\n\n"
        "<b>🆔 用户信息</b>\n"
        "├ {name} · <code>{user_id}</code>\n\n"
        "<b>⚙️ 当前运行状态</b>\n"
        "• 托管账户：{quota}\n"
        "• 在线账户：{online} 个\n\n"
        "<b>◉ 操作面板</b>\n"
        "选择下方功能，即可开始管理您的账户。"
    ),
    "main.quota_unlimited": "∞",
    "main.quota_count": "{count} 个",
    "access.text": (
        "AntiLogin 公益版本已开放使用。\n\n"
        "所有用户均可永久免费使用托管、反登录防护和账户维护功能。"
    ),
    "access.buy": "永久免费使用",
    "support.contact": "联系客服",
    "support.unavailable": "客服资料暂时无法加载，请稍后重试。",
    "support.pointer": "👇",
    "start.qr_cleanup_failed": "二维码消息清理失败，请再次发送 /start 重试。",
    "start.session_releasing": "旧登录会话正在释放中，请稍后重新添加账户。",
    "back.cleanup_failed": "二维码消息清理失败，请点击返回重试",
    "help.text": (
        "📉 使用指南\n\n"
        "① 添加账户\n"
        "• 手机号登录：按提示输入手机号、验证码和二级密码\n"
        "• 扫码登录：使用 Telegram 客户端扫码授权\n"
        "• 上传 session：可直接发送 .session 或 .zip 文件\n\n"
        "② 账户列表\n"
        "• 查看已添加账户的防护状态及最后加载时间\n\n"
        "③ 托管工具\n"
        "• 踢出其他会话、获取验证码和管理二级密码\n"
        "• 清理账户：删除全部对话、联系人，或执行全部清理\n"
        "• 清理操作不可恢复，请确认账户后再执行\n\n"
        "④ 转让账户\n"
        "• 将符合条件的账户转给其他用户\n"
        "• 首次创建满 24 小时后可转让；每次转让间隔 1 小时\n"
        "• 上传 Session 添加的账户不可转让，转让不可撤销\n\n"
        "⑤ 反登录设置\n"
        "• 为指定账户开启或暂停防护\n"
        "• 删除会销毁 Session 并移除托管账户，且不可撤销\n\n"
        "⑥ 重新加载\n"
        "• 立即刷新账户运行状态\n\n"
        "⑦ 登录解限提醒\n"
        "• 登录受限时自动读取官方秒数，也可手动检测并管理提醒\n"
        "• 公益版本不限提醒次数\n\n"
        "⑧ 公益中心\n"
        "• 查看永久免费使用说明\n\n"
        "⑨ 客服支持\n"
        "• 点击主菜单的客服支持，或发送 /support\n\n"
        "由小辞（@APL313）开发并开源，所有人均可依照 MIT License 免费使用和二次开发。"
    ),
    "accounts.empty": "📭 暂无托管账户",
    "accounts.title": "📋 您的账户：\n\n",
    "accounts.last_reload": "最后加载：{time}\n\n",
    "account.add.choose": "请选择添加账户方式：",
    "account.add.phone": "手机号登录",
    "account.add.qr": "扫码登录",
    "account.add.upload": "上传 session",
    "account.phone.prompt": "📱 请输入手机号 (如+8612345678900 或 +1 234 567 8888):",
    "account.phone.invalid": "❌ 手机号格式无效。\n\n示例：\n• +15676548502\n• +1 567 654 8502\n• +44 7911 123456\n\n请重新输入：",
    "account.qr.generating": "正在生成扫码登录二维码，请稍候…",
    "account.qr.instructions": "🖥 请使用 Telegram 手机客户端扫码。\n\n路径：设置 > 设备 > 添加设备\n二维码有效期较短。",
    "account.qr.failed": "❌ 生成二维码失败：{error}",
    "account.qr.login_failed": "❌ 扫码登录失败：{error}",
    "account.qr.no_phone": "❌ 已扫码，但无法读取手机号。请改用手机号登录或上传 session。",
    "account.qr.success": "✅ 扫码登录成功\n\n📱 手机号：{phone}\n🔐 反登录监控：开启\n⏱ 加载时间：{time}",
    "account.qr.password": "🔐 账户已启用两步验证，请输入二级密码：",
    "account.qr.expired": "⏱ 二维码已过期，请重新发起扫码登录。",
    "account.upload.prompt": "📤 请发送 .session 或 .zip 文件",
    "account.client_failed": "❌ 创建客户端失败：{error}",
    "auth.already_logged_in": "✅ 账户已登录！",
    "auth.code_sent": "📱 验证码已发送，请输入您收到的验证码：\n\n⚠️ 注意：验证码通常在 5 分钟内有效",
    "auth.rate_limited": "⏳ 请求过于频繁，请等待 {seconds} 秒后再试",
    "auth.login_code_rate_interval_exceeded": "⏳ 登录验证码请求过于频繁，请 {seconds} 秒后重试。\n\n{rule}",
    "auth.login_code_rate_window_exceeded": "⏳ 已达到登录验证码请求次数上限，请 {seconds} 秒后重试。\n\n{rule}",
    "auth.login_code_rate_storage_failed": "❌ 暂时无法保存登录验证码请求限制，请稍后重试。此次没有请求 Telegram。",
    "auth.login_code_rate_rule": "当前规则：每 {interval} 秒最多 1 次，滚动 {window} 最多 {max_requests} 次。",
    "auth.login_code_rate_window_minutes": "{value} 分钟",
    "auth.login_code_rate_window_seconds": "{value} 秒",
    "auth.send_code_failed": "❌ 发送验证码失败：{error}",
    "auth.failed": "❌ 认证失败：{error}",
    "auth.code_request_expired": "❌ 没有等待验证码的请求或请求已过期",
    "auth.code_attempts_exhausted": "❌ 验证码尝试次数过多，请重新开始登录流程",
    "auth.code_format_invalid": "❌ 验证码格式无效，请输入纯数字验证码（剩余尝试次数：{remaining}）",
    "auth.hosting_init_failed": "❌ 登录成功但托管初始化失败：{error}",
    "auth.login_success": "✅ {phone} 登录成功！",
    "auth.password_required": "🔐 账户已启用两步验证，请输入您的密码：",
    "auth.code_invalid": "❌ 验证码无效，请重新输入（剩余尝试次数：{remaining}）",
    "auth.code_expired": "❌ 验证码已过期，请重新开始登录流程",
    "auth.code_empty": "❌ 验证码不能为空，请输入有效的验证码",
    "auth.operation_rate_limited": "⏳ 操作过于频繁，请等待 {seconds} 秒后再试",
    "auth.login_failed_retry": "❌ 登录失败：{error}（剩余尝试次数：{remaining}）",
    "auth.login_failed_exhausted": "❌ 登录失败且尝试次数已用完：{error}",
    "auth.password_request_expired": "❌ 没有等待密码的请求或请求已过期",
    "auth.password_empty": "❌ 二级密码不能为空",
    "auth.password_attempts_exhausted": "❌ 二级密码尝试次数过多，请重新开始登录流程",
    "auth.password_invalid": "❌ 二级密码错误，请重新输入（剩余尝试次数：{remaining}）",
    "auth.phone_unavailable": "❌ 登录成功，但无法读取账号手机号，请改用手机号登录或上传 session。",
    "auth.password_init_failed": "❌ 二级密码验证通过，但托管初始化失败：{error}",
    "login_unlock.offset_seconds": "{value} 秒",
    "login_unlock.offset_minutes": "{value} 分钟",
    "login_unlock.unlimited": "无限",
    "login_unlock.reminder_time_line": "🔔 提醒时间：{time}",
    "login_unlock.scheduled": "⏳ 登录解限提醒\n\n📱 账户：<code>{phone}</code>\n⏱ 官方限制：{seconds} 秒\n🕒 解限时间：{unlock}\n{reminders}\n📊 监听用量：{quota}",
    "login_unlock.immediate": "⏳ 登录解限提醒\n\n📱 账户：<code>{phone}</code>\n⏱ 官方限制：{seconds} 秒\n🕒 解限时间：{unlock}\n\n已进入最近一次提醒窗口，请在解限后重试。本次不占监听位。",
    "login_unlock.full": "⏳ 登录解限提醒\n\n📱 账户：<code>{phone}</code>\n⏱ 官方限制：{seconds} 秒\n🕒 解限时间：{unlock}\n\n❌ 独立监听额度已满（{quota}），未建立提醒。请进入管理页取消不需要的监听。",
    "login_unlock.save_failed": "❌ 解限时间为 {unlock}，但提醒保存失败，请稍后重试。",
    "login_unlock.unavailable": "❌ 登录解限提醒服务暂不可用，请稍后重试。",
    "login_unlock.manual_available": "✅ 当前没有登录验证码限制\n\n📱 账户：<code>{phone}</code>\n验证码可能已经发送。本次检测已结束，没有进入登录流程。",
    "login_unlock.manual_failed": "❌ 检测登录验证码限制失败，请稍后重试。",
    "login_unlock.manual_remove_failed": "❌ 当前没有登录验证码限制，但旧提醒清理失败，请进入管理页手动取消。",
    "login_unlock.notification": "⏳ 登录即将解限\n\n📱 账户：<code>{phone}</code>\n⏱ 距离解限：{remaining}\n🕒 解限时间：{unlock}\n\n请在解限后重新请求登录验证码。",
    "login_unlock.manual_add": "添加",
    "login_unlock.list_node": "🔔 将在解限前 {remaining}提醒您",
    "login_unlock.list_item": "📱 <code>{phone}</code>\n🕒 解限：{unlock}\n\n{nodes}",
    "login_unlock.account_button": "📱 {phone}",
    "login_unlock.cancel_item": "取消提醒",
    "login_unlock.menu": "⏳ 登录解限提醒\n\n时区：{timezone}\n独立监听额度：{used} / {limit}\n监听不占用托管账户配额。\n\n{items}",
    "login_unlock.empty": "暂无等待中的解限提醒。",
    "login_unlock.choose_account": "请选择账户查看提醒详情。",
    "login_unlock.not_found": "该提醒不存在或已经结束。",
    "login_unlock.cancel_failed": "❌ 取消失败，请稍后重试。",
    "login_unlock.cancelled": "✅ 已取消解限提醒",
    "login_unlock.manual_prompt": "⏳ 检测登录限制\n\n请发送需要检测的手机号。\n\n⚠️ 系统会真实请求一次 Telegram 登录验证码；若当前没有限制，验证码可能会发送到该账户。",
    "login_unlock.manual_full": "❌ 独立监听额度已满（{used} / {limit}）。请先取消其他监听。",
    "login_unlock.manual_checking": "⏳ 正在读取 Telegram 官方登录限制…",
    "login_unlock.timezone_button": "选择时区",
    "login_unlock.timezone_menu": "🕒 选择时区\n\n当前时区：{timezone}\n所有解限与提醒时间都会按所选时区显示。",
    "login_unlock.timezone_selected": "✓ {timezone}",
    "login_unlock.timezone_saved": "✅ 时区已保存",
    "login_unlock.timezone_save_failed": "❌ 时区保存失败，请重试。",
    "account.upload.too_large": "❌ <code>{file}</code> 超过 {limit} 大小限制。",
    "account.upload.releasing": "❌ 旧登录会话正在释放中，请稍后重新上传。",
    "account.upload.processing": "📥 正在处理上传文件…",
    "account.upload.success": "✅ Session 上传成功\n\n📱 手机号：{phone}\n🔐 反登录监控：{status}\n⏰ 加载时间：{time}",
    "account.upload.on": "开启",
    "account.upload.off": "关闭",
    "account.upload.no_info": "✅ Session 上传成功，但未能获取账户信息",
    "account.upload.invalid_format": "❌ <code>{file}</code> 不是有效的 Session 文件。\n\n请发送兼容的 SQLite <code>.session</code> 文件；不支持 StringSession 文本。",
    "account.upload.busy": "❌ 现有账户会话正在使用中，请稍后重新上传。",
    "account.upload.restore_ok": "❌ 新 Session 加载失败，原有 Session 已恢复，请稍后重试。",
    "account.upload.restore_failed": "❌ Session 替换失败，原有会话未能恢复，请联系管理员。",
    "account.upload.invalid": "❌ Session 文件无效或已过期。请检查文件、账户状态和网络连接。",
    "account.upload.failed": "❌ 上传失败：{error}",
    "vip.admin_status": "公益项目管理员",
    "vip.active_status": "永久免费 · 全功能开放",
    "vip.inactive_status": "永久免费 · 全功能开放",
    "vip.benefits_current": "公益开放功能：",
    "vip.benefits_available": "公益开放功能：",
    "vip.features": "实时反登录防护\n多账户托管管理\n登录解限提醒\n自动运行与稳定维护\n不限托管账号数量",
    "vip.thanks": "感谢使用并支持开源公益项目。",
    "vip.invite": "所有用户均可永久免费使用。",
    "vip.upgrade": "永久免费公益使用",
    "vip.select_accounts": "选择启用账户",
    "vip.center_text": "公益中心\n\n{status}\n🆔 <code>{user_id}</code>\n\n{heading}\n{features}\n\n{closing}",
    "subscription.no_selection": "当前订阅无需选择账户",
    "subscription.save": "保存并应用",
    "subscription.selection": "请选择要启用监控的账户\n\n已选择 {selected} / {quota}\n未选择的 Session 会保留，但不会连接或运行监控。",
    "subscription.changed": "订阅状态已变化",
    "subscription.limit": "已达到套餐配额上限",
    "subscription.save_failed": "保存选择失败，请重试",
    "subscription.applied": "已应用，恢复 {count} 个账户",
    "reload.start": "🔄 开始重新加载账户…",
    "reload.done": "📁 重新加载完成\n\n✅ 存活：{alive}\n❄️ 冻结：{frozen}\n❌ 失效：{dead}",
    "reload.failed": "❌ 重新加载失败：{error}",
    "reminder.today": "💎 VIP 到期提醒\n\n您的订阅将在今天到期。\n到期时间：{expiry}",
    "reminder.soon": "💎 VIP 到期提醒\n\n剩余 {days} 天\n到期时间：{expiry}",
    "notify.offline": "⚠️ 托管连接暂时离线\n\n📞 账户：<code>{phone}</code>\n原因：{reason}\n\nSession 已保留，请稍后重新加载或重新添加账户。",
    "notify.code_mode_ended": "⏱ 获取验证码模式已结束\n\n📞 账户：<code>{phone}</code>\n🛡️ 反登录转发已恢复",
    "notify.protection_resumed": "✅ {phone} 的反登录监控已自动开启",
    "notify.transfer_received": "📥 收到账户转让\n📱 账户：{phone}\n👤 转出用户：{source}\n账户已进入您的托管列表。",
    "transfer.success": "✅ 账户转让成功\n\n📱 账户：<code>{phone}</code>\n👤 接收用户：<code>{target}</code>\n\n账户会话与关联凭据已转移。",
    "notify.login_code": "🔢 验证码：<code>{code}</code>\n📞 账户：<code>{phone}</code>\n⏰ 时间：{time}",
    "notify.login_blocked": "🚨 异常登录拦截提醒\n\n⚠️ 发现异常登录行为\n🛡️ 系统已拦截验证码，登录请求强制失效\n\n🔢 验证码：<code>{code}</code>\n📞 目标账户：<code>{phone}</code>\n⏰ 拦截时间：{time}",
    "notify.login_block_failed": "🚨 无法拦截异常登录\n\n请立即检查登录活动。\n🔢 验证码：<code>{code}</code>\n📞 账户：<code>{phone}</code>\n⏰ 时间：{time}",
    "device.unknown": "未知设备",
    "device.location_unknown": "未知位置",
    "device.prompt": "🔐 新设备登录\n\n📱 账户：<code>{phone}</code>\n💻 设备：{device}\n📍 位置：{location}\n⏰ 时间：{time}\n\n{suffix}",
    "device.choose": "请选择是否允许此设备登录。",
    "device.allow": "允许",
    "device.deny": "拒绝",
    "device.auto_denied": "🛡️ 反登录防护已自动拒绝并踢出该设备。",
    "device.expired": "该设备已经退出登录或请求已失效。",
    "device.allowed": "✅ 已允许此设备登录",
    "device.denied": "🚫 已拒绝并踢出此设备",
    "device.frozen": "❄️ 该账号已被冻结，Telegram 暂时禁止允许或拒绝新设备。请求已保留，解冻后可再次处理。",
    "protection.unknown": "未知",
    "protection.offline": "⚠️ 防护未生效 · 连接中断",
    "protection.paused": "⏸️ 暂停中 · 剩余{minutes}分钟",
    "protection.code_mode": "🔵 验证码获取中",
    "protection.active": "🛡️ 防护中",
    "protection.off": "⚪ 防护已关闭",
    "protection.enabled": "✅ 已开启反登录监控",
    "protection.pause_set": "⏸ 已暂停 {minutes} 分钟（到期自动开启）",
    "protection.no_account": "❌ 账户不存在或未托管",
    "protection.empty": "❌ 暂无账户",
    "protection.list": "🔐 选择要操作的账户：\n共 {count} 个账户",
    "protection.detail": "📱 <b>账户：</b> <code>{phone}</code>\n<b>防护状态：</b> {status}\n\n请选择操作：",
    "protection.enable": "✅ 开启",
    "protection.pause": "⏸ 暂停",
    "protection.delete": "🗑 删除",
    "protection.home": "🏠 主菜单",
    "protection.invalid_device": "无效的设备登录请求",
    "protection.device_missing": "该账户已不在您的托管列表中",
    "protection.processing_failed": "处理失败，请稍后重试：{error}",
    "protection.processed": "该请求已处理",
    "protection.delete_confirm": "⚠️ 危险操作\n\n账户：{phone}\n\n这会删除当前会话、销毁 Session 并终止相关任务。操作不可撤销。\n\n是否继续？",
    "protection.confirm_delete": "🗑 确认删除",
    "protection.cancelled": "已取消",
    "protection.processing": "处理中…",
    "protection.delete_failed": "❌ 删除失败：{error}",
    "plans.quota_unlimited": "无限席位",
    "plans.quota": "{quota} 席",
    "plans.catalog": "💎 VIP 订阅\n\n按托管账户数量选择方案。登录解限监听使用独立额度。\n\n✦ GO\n  {go_price} USDT / 30 天 · {go_quota} 托管席\n  登录解限监听 · {go_alerts} 个\n\n✦ PLUS\n  {plus_price} USDT / 30 天 · {plus_quota} 托管席\n  登录解限监听 · {plus_alerts} 个\n  最低增加 {plus_min} 托管席 · 每席 {plus_unit} USDT\n\n✦ PRO\n  {pro_price} USDT / 30 天 · 无限托管席\n  登录解限监听 · 无限\n\n请选择方案。",
    "plans.go": "GO · 轻享",
    "plans.plus": "PLUS · 进阶",
    "plans.plus_custom": "PLUS · 定制席位",
    "plans.pro": "PRO · 尊享",
    "plans.create_failed": "❌ 创建支付失败：{error}",
    "plans.unknown_error": "未知错误",
    "plans.order": "💎 VIP 订单\n\n{change}\n\n方案：{plan}\n托管席位：{quota}\n\n{billing}\n\n订单编号：<code>{order_id}</code>\n\n支付后将在 5 分钟内自动确认。",
    "plans.pay": "立即支付",
    "plans.confirm_upgrade": "核验支付 · 完成升级",
    "plans.confirm": "核验支付",
    "plans.period_line": "{days} 天 · {price} USDT",
    "plans.period_page": "💎 选择订阅周期\n\n{lines}\n\n续费从当前到期日顺延。",
    "plans.period_button": "{days} 天",
    "plans.selection_expired": "订阅选择已失效，请重新进入 VIP 中心",
    "plans.plus_prompt": "💠 PLUS 席位扩容\n\n基础席位：{base}\n最低总席位：{minimum}\n单价：每席 {unit} USDT / 30 天\n\n请输入升级后的总席位数量。",
    "plans.plus_invalid": "❌ {error}\n请重新进入订阅中心选择扩容。",
    "plans.order_wrong_user": "该订单不属于您",
    "plans.checking": "正在检查支付状态…",
    "plans.unpaid": "支付尚未完成",
    "plans.check_failed": "检查失败：{error}",
    "plans.cancelled": "✓ 原订单已取消",
    "plans.already_paid": "订单已经支付，订阅已生效，无法取消",
    "plans.cancel_failed": "取消订单失败",
    "plans.success": "💎 {title}\n\n支付已确认，订阅已激活。\n\n{details}\n\n支付金额：{amount} {coin}\n订单编号：<code>{order_id}</code>",
    "plans.activated": "订阅已生效",
    "plans.upgraded": "权益升级完成",
    "plans.billing_standard": "服务周期：{days} 天\n应付金额：{amount} USDT",
    "plans.billing_upgrade": "剩余计费日：{days}\n当前权益抵扣：{source} USDT\n目标权益：{target} USDT\n应付差价：{amount} USDT\n到期时间：{expiry}",
    "plans.change_new": "开启订阅",
    "plans.change_renewal": "续费订阅",
    "plans.change_upgrade": "升级订阅",
    "plans.change_downgrade": "预约下期方案",
    "plans.change_scheduled": "预订下期服务",
    "plans.change_default": "VIP 订阅",
    "plans.current": "\n\n━━━━━━━━━━━━\n\n{badge} {plan} · 当前方案\n{period}\n托管配额 · {quota}",
    "plans.period_active": "有效期至 {date} · 剩余 {days} 天",
    "plans.period_expiry": "有效期至 {date}",
    "plans.details": "方案：{plan}\n到期时间：{expiry}",
    "payment.confirmed": "💎 支付已确认\n\n{detail}\n\n支付金额：{amount} {coin}\n订单编号：<code>{order_id}</code>",
    "payment.detail": "方案：{plan}\n订阅周期：{days} 天",
    "transfer.remaining_hours_minutes": "{hours}小时{minutes}分钟",
    "transfer.remaining_hours": "{hours}小时",
    "transfer.remaining_minutes": "{minutes}分钟",
    "transfer.locked": "剩余 {remaining}",
    "transfer.page": "🔄 转让账户\n\n请选择要转让的账户：",
    "transfer.not_owned": "❌ 账户不存在或已不在您名下",
    "transfer.upload_locked": "上传 Session 添加的账户不允许转让",
    "transfer.wait": "还需等待约 {remaining}",
    "transfer.target_prompt": "👤 输入接收用户\n\n📱 账户：<code>{phone}</code>\n\n请发送接收方的数字用户 ID。接收方必须是有效 VIP 用户。",
    "transfer.timeout": "❌ 转让操作已超时，请重新进入转让账户。",
    "transfer.invalid_id": "❌ 用户 ID 格式错误，请发送纯数字用户 ID。",
    "transfer.confirm": "⚠️ 确认转让\n\n📱 账户：<code>{phone}</code>\n👤 接收用户：<code>{target}</code>\n\n账户会立即转移，且不可撤销。",
    "transfer.confirm_button": "✅ 确认转让",
    "transfer.cancel": "❌ 取消",
    "transfer.none_pending": "❌ 没有待确认的转让操作",
    "transfer.in_progress": "正在转让账户…",
    "transfer.expired": "❌ 转让请求已失效\n{detail}",
    "transfer.expired_title": "❌ <b>转让请求已失效</b>\n\n{detail}",
    "transfer.pm_only": "仅支持私聊转让",
    "transfer.pm_only_detail": "请在与接收人的一对一聊天中使用。",
    "transfer.inline_title": "🛡 反登录保护",
    "transfer.inline_detail": "拦截异常登录并保护托管账户。",
    "transfer.enter_phone": "请输入账户手机号",
    "transfer.enter_phone_detail": "账户会在接收方确认后立即转让。",
    "transfer.offer_failed": "无法发起账户转让",
    "transfer.offer_title": "转让账户 {phone}",
    "transfer.offer_description": "发送后，对方可在 24 小时内接收",
    "transfer.offer_text": "✈️ 转让给你 <code>{phone}</code>\n\n请在 24 小时内接收",
    "transfer.receive": "📥 接收",
    "transfer.request_expired": "❌ 转让请求已过期",
    "transfer.request_invalid": "❌ 转让请求无效",
    "transfer.self": "❌ 不能接收自己发起的转让",
    "transfer.vip_required": "❌ 公益版本面向所有用户开放账户转让。",
    "transfer.received": "✈️ {name} 已领取 <code>{phone}</code>",
    "transfer.failure_not_owned": "账户已失效、已被接收，或已不在发起者名下。",
    "transfer.failure_source_access": "发起者已无账户转让权限。",
    "transfer.failure_locked": "该账户当前不允许转让。",
    "transfer.failure_too_new": "该账户尚未满足转让条件。",
    "transfer.failure_default": "该账户当前无法继续转让。",
    "hosting.kick": "踢出其他会话",
    "hosting.kick_all": "🚪 一键踢出全部多余设备",
    "hosting.kick_all_confirm": "🚪 一键踢出全部多余设备\n\n将对你名下 {count} 个托管账户，依次终止托管会话之外的所有授权设备，降低账号被盗登或封禁的风险。\n\n每个账户有 3 分钟冷却，请勿频繁操作。\n\n是否继续？",
    "hosting.kick_all_run": "⏳ 正在处理 {count} 个账户，请稍候…",
    "hosting.kick_all_busy": "⏳ 正在处理中，请勿重复点击",
    "hosting.kick_all_result": "🚪 批量踢出完成\n\n✅ 成功：{ok}\n❌ 未完成：{failed}{details}",
    "hosting.code": "获取验证码",
    "hosting.password": "二级密码",
    "hosting.clean": "清理账户",
    "hosting.empty": "📭 暂无托管账户",
    "hosting.page": "🧾 托管工具\n\n请选择要操作的账户：\n共 {count} 个账户",
    "hosting.account_missing": "❌ 账户不存在",
    "hosting.detail": "🧾 托管账户\n\n📱 账户：<code>{phone}</code>\n托管状态：{status}\n\n请选择操作：",
    "hosting.offline": "🔴 连接中断",
    "hosting.frozen": "❄️ 账户冻结",
    "hosting.operation_frozen": "❄️ 该账号已被冻结，Telegram 暂时禁止此设备管理操作。请在解冻后重试。",
    "hosting.recovered_retry": "✅ 托管连接已自动恢复，请重新执行刚才的操作。",
    "hosting.restricted": "⛔️ 操作受限 · 剩余{wait}",
    "hosting.available": "🟢 可操作",
    "hosting.kick_confirm": "🚪 终止其他会话\n\n账户：{phone}\n\n这会终止托管会话之外的所有授权设备。请勿频繁操作。\n\n是否继续？",
    "hosting.confirm_kick": "🚪 确认终止",
    "hosting.logout": "🗑 注销账号（删除 Telegram 账号）",
    "hosting.logout_confirm": "⚠️ 危险操作\n\n账户：{phone}\n\n这会通过 Telegram 永久删除该账号（account.DeleteAccount），账号数据无法恢复。成功后会删除已保存的 Session 文件并移除托管记录。若 Telegram 拒绝，本地数据会保留以便重试。\n\n是否继续？",
    "hosting.confirm_logout": "🗑 确认注销",
    "hosting.logout_done": "✅ {phone} 已注销，Telegram 账号已删除，本地 Session 已清理",
    "hosting.logout_failed": "❌ 注销失败：{error}",
    "hosting.code_error": "🔢 获取验证码模式\n\n📱 账户：<code>{phone}</code>\n\n{message}",
    "hosting.code_active": "🔢 获取验证码模式已开启\n\n📱 账户：<code>{phone}</code>\n\n{message}\n\n该账户收到的 777000 验证码会发送到这里。退出或 30 分钟后恢复反登录转发。",
    "hosting.code_exit": "✅ 退出获取验证码",
    "hosting.clean_offline": "❌ 托管会话离线，无法清理",
    "hosting.clean_menu": "🧹 清理账户\n\n账户：{phone}\n\n请选择清理内容。所有清理操作均不可恢复。",
    "hosting.clean_chats": "删除全部对话",
    "hosting.clean_contacts": "删除全部联系人",
    "hosting.clean_all": "全部清理",
    "hosting.clean_running": "🧹 正在清理账户，请勿重复操作…",
    "hosting.password_menu": "🔐 二级密码\n\n📱 账户：<code>{phone}</code>\n\n请选择处理方式：",
    "hosting.password_reset": "♻️ 重置密码",
    "hosting.password_change": "✏️ 修改/清除",
    "hosting.password_set": "➕ 设置密码",
    "hosting.password_change_prompt": "✏️ 修改二级密码\n\n📱 账户：<code>{phone}</code>\n\n请发送：<code>旧密码 新密码</code>\n清除密码请发送：<code>旧密码 none</code>",
    "hosting.password_set_prompt": "➕ 设置二级密码\n\n📱 账户：<code>{phone}</code>\n\n请发送新二级密码。",
    "hosting.password_state_expired": "❌ 二级密码操作已失效，请重新进入托管菜单。",
    "hosting.password_timeout": "❌ 二级密码输入已超时，请重新操作。",
    "hosting.password_format": "❌ 格式错误，请发送：<code>旧密码 新密码</code>",
    "hosting.password_format_cancelled": "❌ 格式错误次数过多，操作已取消。",
    "hosting.password_empty": "❌ 二级密码不能为空，请重新输入。",
    "hosting.password_empty_cancelled": "❌ 空密码次数过多，操作已取消。",
    "hosting.password_old_cancelled": "❌ 旧二级密码错误次数过多，操作已取消。",
    "hosting.password_retry": "{result}\n\n请重新发送：<code>旧密码 新密码</code>",
    "hosting.password_result": "🔐 二级密码结果\n\n📱 账户：<code>{phone}</code>\n\n{result}",
    "hosting.clean_warn_chats": "• 删除所有私聊；可能退出群组/频道并拉黑机器人",
    "hosting.clean_warn_contacts": "• 删除全部联系人",
    "hosting.clean_confirm": "⚠️ 确认清理账户\n\n账户：{phone}\n操作：{action}\n\n{warnings}\n\n此操作不可恢复，是否继续？",
    "hosting.clean_confirm_button": "确认清理",
    "hosting.password_reset_page": "🔐 官方二级密码重置\n\n📱 账户：<code>{phone}</code>\n\n{result}\n\n等待期内请勿退出托管会话。",
    "about.long_description": (
        "🛡️ 反登录托管服务 · 使用说明与服务介绍\n\n"
        "本项目致力于为 Telegram 账户管理提供清晰、集中且便于操作的工具入口。用户可以根据自己的实际需求添加账户，并在统一的面板中查看账户数量、连接状态和相关管理选项。界面会尽可能把每一步操作的用途、当前状态以及需要注意的事项说明清楚，让日常管理更有条理。\n\n"
        "在账户接入方面，系统提供手机号登录、二维码授权以及 Session 文件导入等入口。不同接入方式的操作步骤并不完全相同，请始终按照机器人当前显示的提示完成验证。验证码、二级密码和 Session 文件都属于重要的账户凭据，请勿发送给陌生人，也不要在不可信的设备或网页中输入。使用前请确认你拥有该账户的合法控制权，并了解 Telegram 自身的登录与安全规则。\n\n"
        "账户列表用于集中查看已经添加的账户。托管工具则将常用管理项目整理在一起，例如查看账户状态、获取账户收到的登录验证码、管理二级密码，以及根据需要执行对话或联系人的清理。部分操作可能影响账户中的现有数据或其他已登录设备，因此系统会在适当位置提供确认提示。请认真阅读确认内容，不要为了测试功能而随意执行不可恢复的操作。\n\n"
        "反登录设置用于管理指定账户的防护状态。开启或暂停防护前，请先确认所选账户正确，并留意页面显示的运行状态。重新加载功能可用于刷新账户状态；当网络波动或服务暂时不可用时，可以稍后再试，不建议在短时间内连续重复提交相同请求。\n\n"
        "如果账户符合转让条件，用户可以通过转让入口将账户交接给符合要求的其他用户。转让涉及账户控制权变化，执行前务必核对接收方信息、账户信息和页面列出的限制。转让完成后可能无法撤销，请不要将此功能用于不明来源的账户或未经本人同意的账户。\n\n"
        "VIP 中心用于查看当前订阅状态、可用额度、套餐信息和相关权益。具体功能范围、账户数量、有效期限以及支付结果，以机器人实时展示的信息为准。如果订单状态异常、支付结果未及时更新，建议保留订单编号和必要的页面信息，并通过官方客服入口联系管理员处理；请勿向任何人透露验证码、二级密码或完整 Session 内容。\n\n"
        "我们希望通过简洁的菜单、明确的提示和集中的状态展示，帮助用户更容易理解每项功能的作用。请在每次操作前确认目标账户，谨慎处理涉及删除、注销、清理、转让或安全设置的项目，并定期检查账户的登录设备与安全状态。任何自动化工具都不能替代用户本人对账户安全的判断。\n\n"
        "本项目由小辞（@APL313）开发并开源。欢迎在遵守适用法律、Telegram 服务条款及项目许可证的前提下学习、使用和进行二次开发。使用本项目即表示你理解相关操作可能带来的影响，并同意自行承担账户管理和数据处理责任。"
    ),
}


EN: Dict[str, str] = {
    "language.name": "English",
    "language.menu": "Language",
    "language.choose": "请选择界面语言\nChoose a language",
    "language.saved": "Language set to English",
    "language.save_failed": "Could not save the language. Try again.",
    "language.current": "Current language: English",
    "common.back": "Back",
    "common.previous": "⬅️ Previous",
    "common.next": "Next ➡️",
    "common.no_access": "❌ No access",
    "common.starting": "⏳ Hosted accounts are still loading. Try again shortly.",
    "common.user": "User",
    "main.add_account": "Add account",
    "main.login_unlock": "Unlock alerts",
    "main.more": "More",
    "main.more_text": "More features\n\nChoose a feature:",
    "main.account_list": "Accounts",
    "main.hosting_tools": "Tools",
    "main.vip_center": "Free Center",
    "main.transfer_account": "Transfer",
    "main.reload": "Reload",
    "main.antilogin": "Protection",
    "main.support": "Support",
    "main.help": "Help",
    "main.admin": "Admin panel",
    "main.text": (
        "🛡️ 𝑨𝒏𝒕𝒊𝒍𝒐𝒈𝒊𝒏 · Account Protection &amp; Hosting\n\n"
        "Welcome to <b>AntiLogin</b>! This bot provides Telegram account hosting, login monitoring, and account-management tools in one place.\n\n"
        "<b>🛡️ What you can do</b>\n"
        "• <b>Login monitoring:</b> Monitor new-device login requests and handle suspicious devices according to your protection settings.\n"
        "• <b>Multi-account hosting:</b> Add and manage multiple Telegram accounts from one control panel.\n"
        "• <b>Account maintenance:</b> Manage other sessions, retrieve login codes, and access two-step-verification tools.\n"
        "• <b>Background monitoring:</b> Keep configured monitoring tasks running while the account connection is healthy and protection is enabled.\n"
        "• <b>Extra tools:</b> Use account cleanup, account transfer, status reload, and login-unlock reminders.\n\n"
        "<b>📌 Getting started</b>\n"
        "<blockquote>Select “Add Account” and follow the instructions to sign in by phone, QR code, or a supported Session file. After adding an account, open “Protection” to configure its safeguards.</blockquote>\n\n"
        "<b>🆔 Account</b>\n"
        "├ {name} · <code>{user_id}</code>\n\n"
        "<b>⚙️ Current status</b>\n"
        "• Hosted accounts: {quota}\n"
        "• Online accounts: {online}\n\n"
        "<b>◉ Control panel</b>\n"
        "Choose a feature below to start managing your accounts."
    ),
    "main.quota_unlimited": "∞",
    "main.quota_count": "{count}",
    "access.text": (
        "The AntiLogin community edition is open to everyone.\n\n"
        "All users can use hosting, login protection, and account maintenance for free."
    ),
    "access.buy": "Free access",
    "support.contact": "Contact support",
    "support.unavailable": "Support is unavailable. Try again later.",
    "support.pointer": "👇",
    "start.qr_cleanup_failed": "Could not clear the QR message. Send /start again.",
    "start.session_releasing": "The previous login is closing. Try adding the account again shortly.",
    "back.cleanup_failed": "Could not clear the QR message. Tap Back to retry.",
    "help.text": (
        "📉 Help\n\n"
        "1. Add an account by phone, QR code, or a .session/.zip file.\n"
        "2. Accounts shows protection and connection status.\n"
        "3. Tools manages sessions, login codes, passwords, and account cleanup.\n"
        "   Cleanup can delete all chats, contacts, or everything. It cannot be undone.\n"
        "4. Transfer sends an eligible account to another user. Transfers are final.\n"
        "5. Protection can be enabled, paused, or removed per account. Removal deletes its session.\n"
        "6. Reload refreshes account status.\n"
        "7. Login unlock alerts read Telegram's official wait and are free to use without a plan limit.\n"
        "8. Free Center explains the community access policy.\n"
        "9. Use Support or /support for help.\n\n"
        "Developed and open-sourced by 小辞 (@APL313). Free for everyone to use and modify under the MIT License."
    ),
    "accounts.empty": "📭 No hosted accounts",
    "accounts.title": "📋 Your accounts:\n\n",
    "accounts.last_reload": "Last loaded: {time}\n\n",
    "account.add.choose": "Choose how to add an account:",
    "account.add.phone": "Phone number",
    "account.add.qr": "QR code",
    "account.add.upload": "Upload session",
    "account.phone.prompt": "📱 Send the phone number, including country code:",
    "account.phone.invalid": "❌ Invalid phone number.\n\nExamples:\n• +15676548502\n• +1 567 654 8502\n• +44 7911 123456\n\nTry again:",
    "account.qr.generating": "Creating a QR code…",
    "account.qr.instructions": "🖥 Scan this code in Telegram.\n\nSettings > Devices > Link Desktop Device\nThe code expires soon.",
    "account.qr.failed": "❌ Could not create the QR code: {error}",
    "account.qr.login_failed": "❌ QR login failed: {error}",
    "account.qr.no_phone": "❌ The phone number could not be read. Use phone login or upload a session.",
    "account.qr.success": "✅ QR login complete\n\n📱 Phone: {phone}\n🔐 Protection: On\n⏱ Loaded: {time}",
    "account.qr.password": "🔐 Two-step verification is enabled. Send the password:",
    "account.qr.expired": "⏱ The QR code expired. Start QR login again.",
    "account.upload.prompt": "📤 Send a .session or .zip file",
    "account.client_failed": "❌ Could not create the client: {error}",
    "auth.already_logged_in": "✅ The account is already signed in.",
    "auth.code_sent": "📱 Login code sent. Enter the code you received.\n\n⚠️ Login codes usually expire within 5 minutes.",
    "auth.rate_limited": "⏳ Too many login-code requests. Try again in {seconds} seconds.",
    "auth.login_code_rate_interval_exceeded": "⏳ Login-code requests are too frequent. Try again in {seconds} seconds.\n\n{rule}",
    "auth.login_code_rate_window_exceeded": "⏳ You have reached the login-code request limit. Try again in {seconds} seconds.\n\n{rule}",
    "auth.login_code_rate_storage_failed": "❌ The login-code request limit could not be saved. Try again later. Telegram was not contacted.",
    "auth.login_code_rate_rule": "Current rule: at most 1 request every {interval} seconds and {max_requests} requests per rolling {window}.",
    "auth.login_code_rate_window_minutes": "{value} minutes",
    "auth.login_code_rate_window_seconds": "{value} seconds",
    "auth.send_code_failed": "❌ Could not send the login code: {error}",
    "auth.failed": "❌ Authentication failed: {error}",
    "auth.code_request_expired": "❌ There is no pending login-code request, or it has expired.",
    "auth.code_attempts_exhausted": "❌ Too many incorrect code attempts. Restart the login flow.",
    "auth.code_format_invalid": "❌ Enter a numeric login code. Attempts remaining: {remaining}.",
    "auth.hosting_init_failed": "❌ Login succeeded, but hosted-account setup failed: {error}",
    "auth.login_success": "✅ {phone} signed in successfully.",
    "auth.password_required": "🔐 Two-step verification is enabled. Enter the account password.",
    "auth.code_invalid": "❌ The login code is invalid. Attempts remaining: {remaining}.",
    "auth.code_expired": "❌ The login code has expired. Restart the login flow.",
    "auth.code_empty": "❌ The login code cannot be empty.",
    "auth.operation_rate_limited": "⏳ Too many attempts. Try again in {seconds} seconds.",
    "auth.login_failed_retry": "❌ Login failed: {error}. Attempts remaining: {remaining}.",
    "auth.login_failed_exhausted": "❌ Login failed and no attempts remain: {error}",
    "auth.password_request_expired": "❌ There is no pending password request, or it has expired.",
    "auth.password_empty": "❌ The two-step verification password cannot be empty.",
    "auth.password_attempts_exhausted": "❌ Too many incorrect password attempts. Restart the login flow.",
    "auth.password_invalid": "❌ The two-step verification password is incorrect. Attempts remaining: {remaining}.",
    "auth.phone_unavailable": "❌ Login succeeded, but the phone number could not be read. Use phone login or upload a session.",
    "auth.password_init_failed": "❌ The password was accepted, but hosted-account setup failed: {error}",
    "login_unlock.offset_seconds": "{value} seconds",
    "login_unlock.offset_minutes": "{value} minutes",
    "login_unlock.unlimited": "Unlimited",
    "login_unlock.reminder_time_line": "🔔 Alert time: {time}",
    "login_unlock.scheduled": "⏳ Login unlock alert\n\n📱 Account: <code>{phone}</code>\n⏱ Official limit: {seconds} seconds\n🕒 Unlock time: {unlock}\n{reminders}\n📊 Alert usage: {quota}",
    "login_unlock.immediate": "⏳ Login unlock alert\n\n📱 Account: <code>{phone}</code>\n⏱ Official limit: {seconds} seconds\n🕒 Unlock time: {unlock}\n\nThe final alert window has already started. Retry after the unlock time. This does not use an alert slot.",
    "login_unlock.full": "⏳ Login unlock alert\n\n📱 Account: <code>{phone}</code>\n⏱ Official limit: {seconds} seconds\n🕒 Unlock time: {unlock}\n\n❌ The independent alert limit is full ({quota}). No alert was created. Cancel an existing alert in the management page.",
    "login_unlock.save_failed": "❌ The unlock time is {unlock}, but the alert could not be saved. Try again later.",
    "login_unlock.unavailable": "❌ Login unlock alerts are temporarily unavailable.",
    "login_unlock.manual_available": "✅ Login codes are not currently restricted\n\n📱 Account: <code>{phone}</code>\nA code may have been sent. The probe is finished and the login flow was not continued.",
    "login_unlock.manual_failed": "❌ Could not check the login-code restriction. Try again later.",
    "login_unlock.manual_remove_failed": "❌ Login codes are not restricted, but the previous alert could not be removed. Cancel it from the management page.",
    "login_unlock.notification": "⏳ Login unlock approaching\n\n📱 Account: <code>{phone}</code>\n⏱ Time remaining: {remaining}\n🕒 Unlock time: {unlock}\n\nRequest a new login code after the unlock time.",
    "login_unlock.manual_add": "Add",
    "login_unlock.list_node": "🔔 We’ll remind you {remaining} before unlock",
    "login_unlock.list_item": "📱 <code>{phone}</code>\n🕒 Unlocks: {unlock}\n\n{nodes}",
    "login_unlock.account_button": "📱 {phone}",
    "login_unlock.cancel_item": "Cancel alert",
    "login_unlock.menu": "⏳ Login unlock alerts\n\nTime zone: {timezone}\nIndependent alert limit: {used} / {limit}\nAlerts do not use hosted-account seats.\n\n{items}",
    "login_unlock.empty": "No login unlock alerts are waiting.",
    "login_unlock.choose_account": "Choose an account to view its alert details.",
    "login_unlock.not_found": "This alert does not exist or has already ended.",
    "login_unlock.cancel_failed": "❌ Could not cancel the alert. Try again later.",
    "login_unlock.cancelled": "✅ Login unlock alert cancelled",
    "login_unlock.manual_prompt": "⏳ Check a login restriction\n\nSend the phone number to check.\n\n⚠️ The system will make a real Telegram login-code request. If the account is not restricted, a code may be sent.",
    "login_unlock.manual_full": "❌ The independent alert limit is full ({used} / {limit}). Cancel another alert first.",
    "login_unlock.manual_checking": "⏳ Reading Telegram's official login restriction…",
    "login_unlock.timezone_button": "Time zone",
    "login_unlock.timezone_menu": "🕒 Choose a time zone\n\nCurrent time zone: {timezone}\nAll unlock and alert times use the selected time zone.",
    "login_unlock.timezone_selected": "✓ {timezone}",
    "login_unlock.timezone_saved": "✅ Time zone saved",
    "login_unlock.timezone_save_failed": "❌ Could not save the time zone. Try again.",
    "account.upload.too_large": "❌ <code>{file}</code> exceeds the {limit} limit.",
    "account.upload.releasing": "❌ The previous login is closing. Upload again shortly.",
    "account.upload.processing": "📥 Processing the file…",
    "account.upload.success": "✅ Session uploaded\n\n📱 Phone: {phone}\n🔐 Protection: {status}\n⏰ Loaded: {time}",
    "account.upload.on": "On",
    "account.upload.off": "Off",
    "account.upload.no_info": "✅ Session uploaded, but account details were unavailable.",
    "account.upload.invalid_format": "❌ <code>{file}</code> is not a valid Session file.\n\nSend a compatible SQLite <code>.session</code> file. StringSession text is not supported.",
    "account.upload.busy": "❌ This account session is in use. Try again shortly.",
    "account.upload.restore_ok": "❌ The new Session failed to load. The previous Session was restored.",
    "account.upload.restore_failed": "❌ Session replacement failed and recovery failed. Contact an administrator.",
    "account.upload.invalid": "❌ The Session is invalid or expired. Check the file, account, and connection.",
    "account.upload.failed": "❌ Upload failed: {error}",
    "vip.admin_status": "Community administrator",
    "vip.active_status": "Free forever · All features enabled",
    "vip.inactive_status": "Free forever · All features enabled",
    "vip.benefits_current": "Community features:",
    "vip.benefits_available": "Community features:",
    "vip.features": "Login protection\nMulti-account hosting\nLogin unlock reminders\nAutomatic monitoring\nUnlimited hosted accounts",
    "vip.thanks": "Thank you for supporting this open-source community project.",
    "vip.invite": "All users can use the project for free.",
    "vip.upgrade": "Free community access",
    "vip.select_accounts": "Select active accounts",
    "vip.center_text": "Free Center\n\n{status}\nID: <code>{user_id}</code>\n\n{heading}\n{features}\n\n{closing}",
    "subscription.no_selection": "This plan does not require account selection.",
    "subscription.save": "Save and apply",
    "subscription.selection": "Choose monitored accounts\n\nSelected: {selected}/{quota}\nUnselected Sessions are kept but remain offline.",
    "subscription.changed": "Subscription changed. Refresh this page.",
    "subscription.limit": "Plan limit reached",
    "subscription.save_failed": "Could not save the selection. Try again.",
    "subscription.applied": "Applied. {count} accounts resumed.",
    "reload.start": "🔄 Reloading accounts…",
    "reload.done": "📁 Reload complete\n\n✅ Active: {alive}\n❄️ Frozen: {frozen}\n❌ Invalid: {dead}",
    "reload.failed": "❌ Reload failed: {error}",
    "reminder.today": "💎 VIP expires today\n\nExpires: {expiry}",
    "reminder.soon": "💎 VIP expires in {days} days\n\nExpires: {expiry}",
    "notify.offline": "⚠️ Hosting connection offline\n\n📞 Account: <code>{phone}</code>\nReason: {reason}\n\nThe Session was kept. Reload or add the account again later.",
    "notify.code_mode_ended": "⏱ Login-code mode ended\n\n📞 Account: <code>{phone}</code>\n🛡️ Protection forwarding restored",
    "notify.protection_resumed": "✅ Protection resumed for {phone}",
    "notify.transfer_received": "📥 Account transfer received\n📱 Account: {phone}\n👤 Transferred by: {source}\nThe account has been added to your hosted accounts.",
    "transfer.success": "✅ Account transferred\n\n📱 Account: <code>{phone}</code>\n👤 Recipient: <code>{target}</code>\n\nThe Session and linked credentials were moved.",
    "notify.login_code": "🔢 Code: <code>{code}</code>\n📞 Account: <code>{phone}</code>\n⏰ Time: {time}",
    "notify.login_blocked": "🚨 Suspicious login blocked\n\n🔢 Code: <code>{code}</code>\n📞 Account: <code>{phone}</code>\n⏰ Time: {time}",
    "notify.login_block_failed": "🚨 Suspicious login not blocked\n\nCheck login activity now.\n🔢 Code: <code>{code}</code>\n📞 Account: <code>{phone}</code>\n⏰ Time: {time}",
    "device.unknown": "Unknown device",
    "device.location_unknown": "Unknown location",
    "device.prompt": "🔐 Unknown device login\n\n📱 Account: <code>{phone}</code>\n💻 Device: {device}\n📍 Location: {location}\n⏰ Time: {time}\n\n{suffix}",
    "device.choose": "Allow this device?",
    "device.allow": "Allow",
    "device.deny": "Deny",
    "device.auto_denied": "🛡️ Protection denied and removed this device.",
    "device.expired": "This device is signed out or the request expired.",
    "device.allowed": "✅ Device allowed",
    "device.denied": "🚫 Device denied and removed",
    "device.frozen": "❄️ Account frozen. Retry this device request after recovery.",
    "protection.unknown": "Unknown",
    "protection.offline": "⚠️ Offline",
    "protection.paused": "⏸️ Paused · {minutes} min left",
    "protection.code_mode": "🔵 Receiving codes",
    "protection.active": "🛡️ On",
    "protection.off": "⚪ Off",
    "protection.enabled": "✅ Protection enabled",
    "protection.pause_set": "⏸ Paused for {minutes} minutes",
    "protection.no_account": "❌ Account not found",
    "protection.empty": "❌ No accounts",
    "protection.list": "🔐 Choose an account\n{count} accounts",
    "protection.detail": "📱 <b>Account:</b> <code>{phone}</code>\n<b>Protection:</b> {status}\n\nChoose an action:",
    "protection.enable": "✅ Enable",
    "protection.pause": "⏸ Pause",
    "protection.delete": "🗑 Delete",
    "protection.home": "🏠 Home",
    "protection.invalid_device": "Invalid device request",
    "protection.device_missing": "This account is no longer hosted by you.",
    "protection.processing_failed": "Could not process the request: {error}",
    "protection.processed": "Request already processed",
    "protection.delete_confirm": "⚠️ Delete account\n\nAccount: {phone}\n\nThis deletes the Session and stops its tasks. This cannot be undone.\n\nContinue?",
    "protection.confirm_delete": "🗑 Delete",
    "protection.cancelled": "Cancelled",
    "protection.processing": "Processing…",
    "protection.delete_failed": "❌ Delete failed: {error}",
    "plans.quota_unlimited": "Unlimited",
    "plans.quota": "{quota} seats",
    "plans.catalog": "💎 VIP plans\n\nChoose by hosted-account limit. Login unlock alerts use a separate allowance.\n\n✦ GO\n  {go_price} USDT / 30 days · {go_quota} hosted seats\n  Login unlock alerts · {go_alerts}\n\n✦ PLUS\n  {plus_price} USDT / 30 days · {plus_quota} hosted seats\n  Login unlock alerts · {plus_alerts}\n  Add at least {plus_min} hosted seats · {plus_unit} USDT each\n\n✦ PRO\n  {pro_price} USDT / 30 days · Unlimited hosted seats\n  Login unlock alerts · Unlimited\n\nChoose a plan.",
    "plans.go": "GO",
    "plans.plus": "PLUS",
    "plans.plus_custom": "PLUS custom",
    "plans.pro": "PRO",
    "plans.create_failed": "❌ Could not create payment: {error}",
    "plans.unknown_error": "Unknown error",
    "plans.order": "💎 VIP order\n\n{change}\n\nPlan: {plan}\nHosted seats: {quota}\n\n{billing}\n\nOrder: <code>{order_id}</code>\n\nPayment is checked automatically within 5 minutes.",
    "plans.pay": "Pay now",
    "plans.confirm_upgrade": "Check payment and upgrade",
    "plans.confirm": "Check payment",
    "plans.period_line": "{days} days · {price} USDT",
    "plans.period_page": "💎 Choose a billing period\n\n{lines}\n\nRenewals start after the current plan expires.",
    "plans.period_button": "{days} days",
    "plans.selection_expired": "The selection expired. Open VIP again.",
    "plans.plus_prompt": "💠 Add PLUS seats\n\nBase seats: {base}\nMinimum total: {minimum}\nPrice: {unit} USDT per seat / 30 days\n\nSend the new total seat count.",
    "plans.plus_invalid": "❌ {error}\nOpen VIP and choose the upgrade again.",
    "plans.order_wrong_user": "This order belongs to another user.",
    "plans.checking": "Checking payment…",
    "plans.unpaid": "Payment is not complete.",
    "plans.check_failed": "Check failed: {error}",
    "plans.cancelled": "✓ Order cancelled",
    "plans.already_paid": "The order is paid and cannot be cancelled.",
    "plans.cancel_failed": "Could not cancel the order",
    "plans.success": "💎 {title}\n\nPayment confirmed.\n\n{details}\n\nPaid: {amount} {coin}\nOrder: <code>{order_id}</code>",
    "plans.activated": "VIP activated",
    "plans.upgraded": "Upgrade complete",
    "plans.billing_standard": "Period: {days} days\nAmount: {amount} USDT",
    "plans.billing_upgrade": "Billable days: {days}\nCurrent credit: {source} USDT\nTarget value: {target} USDT\nAmount due: {amount} USDT\nExpiry: {expiry}",
    "plans.change_new": "New subscription",
    "plans.change_renewal": "Renewal",
    "plans.change_upgrade": "Upgrade",
    "plans.change_downgrade": "Next plan",
    "plans.change_scheduled": "Scheduled renewal",
    "plans.change_default": "VIP subscription",
    "plans.current": "\n\n━━━━━━━━━━━━\n\n{badge} {plan} · Current\n{period}\nHosted seats: {quota}",
    "plans.period_active": "Expires {date} · {days} days left",
    "plans.period_expiry": "Expires {date}",
    "plans.details": "Plan: {plan}\nExpires: {expiry}",
    "payment.confirmed": "💎 Payment confirmed\n\n{detail}\n\nPaid: {amount} {coin}\nOrder: <code>{order_id}</code>",
    "payment.detail": "Plan: {plan}\nPeriod: {days} days",
    "transfer.remaining_hours_minutes": "{hours}h {minutes}m",
    "transfer.remaining_hours": "{hours}h",
    "transfer.remaining_minutes": "{minutes}m",
    "transfer.locked": "Wait {remaining}",
    "transfer.page": "🔄 Transfer account\n\nPlease select the account to transfer:",
    "transfer.not_owned": "❌ Account not found",
    "transfer.upload_locked": "Uploaded Sessions cannot be transferred.",
    "transfer.wait": "Wait about {remaining}",
    "transfer.target_prompt": "👤 Recipient\n\n📱 Account: <code>{phone}</code>\n\nSend the recipient's numeric user ID. They must have VIP.",
    "transfer.timeout": "❌ Transfer expired. Start again.",
    "transfer.invalid_id": "❌ Send a numeric user ID.",
    "transfer.confirm": "⚠️ Confirm transfer\n\n📱 Account: <code>{phone}</code>\n👤 Recipient: <code>{target}</code>\n\nThe account moves immediately. This cannot be undone.",
    "transfer.confirm_button": "✅ Transfer",
    "transfer.cancel": "❌ Cancel",
    "transfer.none_pending": "❌ No transfer to confirm",
    "transfer.in_progress": "Transferring…",
    "transfer.expired": "❌ Transfer expired\n{detail}",
    "transfer.expired_title": "❌ <b>Transfer expired</b>\n\n{detail}",
    "transfer.pm_only": "Private chats only",
    "transfer.pm_only_detail": "Use this in a one-to-one chat with the recipient.",
    "transfer.inline_title": "🛡 Login protection",
    "transfer.inline_detail": "Blocks suspicious logins for hosted accounts.",
    "transfer.enter_phone": "Enter the account phone number",
    "transfer.enter_phone_detail": "The account transfers when the recipient accepts.",
    "transfer.offer_failed": "Cannot transfer this account",
    "transfer.offer_title": "Transfer {phone}",
    "transfer.offer_description": "The recipient has 24 hours to accept",
    "transfer.offer_text": "✈️ Account transfer: <code>{phone}</code>\n\nAccept within 24 hours",
    "transfer.receive": "📥 Accept",
    "transfer.request_expired": "❌ Transfer expired",
    "transfer.request_invalid": "❌ Invalid transfer",
    "transfer.self": "❌ You cannot receive your own transfer",
    "transfer.vip_required": "❌ Account transfer is available to community users.",
    "transfer.received": "✈️ {name} received <code>{phone}</code>",
    "transfer.failure_not_owned": "The account is unavailable or no longer belongs to the sender.",
    "transfer.failure_source_access": "The sender can no longer transfer accounts.",
    "transfer.failure_locked": "This account cannot be transferred.",
    "transfer.failure_too_new": "This account is not yet eligible for transfer.",
    "transfer.failure_default": "This account cannot be transferred now.",
    "hosting.kick": "Sign out other sessions",
    "hosting.kick_all": "🚪 Sign out all extra devices",
    "hosting.kick_all_confirm": "🚪 Sign out all extra devices\n\nThis signs out every authorized device except the hosted session on each of your {count} hosted accounts, lowering the risk of takeover or bans.\n\nEach account has a 3-minute cooldown. Do not run it repeatedly.\n\nContinue?",
    "hosting.kick_all_run": "⏳ Processing {count} accounts, please wait…",
    "hosting.kick_all_busy": "⏳ Already running, please wait.",
    "hosting.kick_all_result": "🚪 Bulk sign-out finished\n\n✅ Succeeded: {ok}\n❌ Not completed: {failed}{details}",
    "hosting.code": "Get login codes",
    "hosting.password": "Two-step password",
    "hosting.clean": "Clean account",
    "hosting.empty": "📭 No hosted accounts",
    "hosting.page": "🧾 Tools\n\nChoose an account\n{count} accounts",
    "hosting.account_missing": "❌ Account not found",
    "hosting.detail": "🧾 Hosted account\n\n📱 Account: <code>{phone}</code>\nStatus: {status}\n\nChoose an action:",
    "hosting.offline": "🔴 Offline",
    "hosting.frozen": "❄️ Frozen",
    "hosting.operation_frozen": "❄️ Account frozen. Try again after recovery.",
    "hosting.recovered_retry": "✅ The hosted connection recovered automatically. Retry the operation.",
    "hosting.restricted": "⛔️ Wait {wait}",
    "hosting.available": "🟢 Ready",
    "hosting.kick_confirm": "🚪 Sign out other sessions\n\nAccount: {phone}\n\nThis signs out every authorized device except the hosted session. Do not run it repeatedly.\n\nContinue?",
    "hosting.confirm_kick": "🚪 Sign out",
    "hosting.logout": "🗑 Log out (delete Telegram account)",
    "hosting.logout_confirm": "⚠️ Dangerous action\n\nAccount: {phone}\n\nThis permanently deletes the Telegram account via account.DeleteAccount. Its data cannot be recovered. On success the saved Session file and hosting record are removed. If Telegram refuses, local data is kept so you can retry.\n\nContinue?",
    "hosting.confirm_logout": "🗑 Confirm log out",
    "hosting.logout_done": "✅ {phone} logged out: Telegram account deleted and local Session cleared",
    "hosting.logout_failed": "❌ Log out failed: {error}",
    "hosting.code_error": "🔢 Login-code mode\n\n📱 Account: <code>{phone}</code>\n\n{message}",
    "hosting.code_active": "🔢 Login-code mode on\n\n📱 Account: <code>{phone}</code>\n\n{message}\n\nCodes from 777000 will be sent here. Protection forwarding resumes when you exit or after 30 minutes.",
    "hosting.code_exit": "✅ Exit code mode",
    "hosting.clean_offline": "❌ Hosted account is offline",
    "hosting.clean_menu": "🧹 Clean account\n\nAccount: {phone}\n\nChoose what to delete. This cannot be undone.",
    "hosting.clean_chats": "Delete all chats",
    "hosting.clean_contacts": "Delete all contacts",
    "hosting.clean_all": "Delete everything",
    "hosting.clean_running": "🧹 Cleaning account…",
    "hosting.password_menu": "🔐 Two-step password\n\n📱 Account: <code>{phone}</code>\n\nChoose an action:",
    "hosting.password_reset": "♻️ Reset password",
    "hosting.password_change": "✏️ Change or clear",
    "hosting.password_set": "➕ Set password",
    "hosting.password_change_prompt": "✏️ Change password\n\n📱 Account: <code>{phone}</code>\n\nSend: <code>old-password new-password</code>\nTo clear it, send: <code>old-password none</code>",
    "hosting.password_set_prompt": "➕ Set password\n\n📱 Account: <code>{phone}</code>\n\nSend the new password.",
    "hosting.password_state_expired": "❌ Password action expired. Open Tools again.",
    "hosting.password_timeout": "❌ Password input timed out. Try again.",
    "hosting.password_format": "❌ Send: <code>old-password new-password</code>",
    "hosting.password_format_cancelled": "❌ Too many invalid inputs. Action cancelled.",
    "hosting.password_empty": "❌ Password cannot be empty.",
    "hosting.password_empty_cancelled": "❌ Too many empty inputs. Action cancelled.",
    "hosting.password_old_cancelled": "❌ Too many incorrect passwords. Action cancelled.",
    "hosting.password_retry": "{result}\n\nSend: <code>old-password new-password</code>",
    "hosting.password_result": "🔐 Password result\n\n📱 Account: <code>{phone}</code>\n\n{result}",
    "hosting.clean_warn_chats": "• Delete private chats; groups/channels may be left and bots blocked",
    "hosting.clean_warn_contacts": "• Delete all contacts",
    "hosting.clean_confirm": "⚠️ Confirm cleanup\n\nAccount: {phone}\nAction: {action}\n\n{warnings}\n\nThis cannot be undone. Continue?",
    "hosting.clean_confirm_button": "Clean account",
    "hosting.password_reset_page": "🔐 Reset two-step password\n\n📱 Account: <code>{phone}</code>\n\n{result}\n\nDo not sign out of the hosted session during the waiting period.",
}


ADMIN_ZH: Dict[str, str] = {
    "admin.access_denied": "❌ 您不是管理员",
    "admin.main.entry": "管理面板",
    "admin.common.unknown": "未知",
    "admin.common.none": "无",
    "admin.common.unlimited": "无限",
    "admin.common.seats": "{count} 席",
    "admin.common.audit_warning": "⚠️ 操作已完成，但审计记录失败。",
    "admin.common.query_audit_warning": "⚠️ 查询成功，但审计记录失败。",
    "admin.common.cancel": "取消",
    "admin.common.confirm": "确认执行",
    "admin.common.save": "确认保存",
    "admin.common.cancelled": "已取消",
    "admin.common.cancelled_text": "已取消操作。",
    "admin.common.expired_or_processed": "操作已失效或已处理",
    "admin.common.confirm_expired": "确认已过期",
    "admin.common.state_changed": "用户状态已变化，请重新发起",
    "admin.common.running": "正在执行…",
    "admin.common.failed_safe": "❌ 操作失败，数据未安全完成变更。",
    "admin.common.payment_unavailable": "支付系统尚未初始化",
    "admin.panel.text": (
        "公益项目管理控制台\n\n"
        "用户与账号数据请进入统计表查看。\n"
        "所有功能永久免费开放，不设付费套餐、充值或续费。\n\n"
        "🕒 更新：{updated_at}"
    ),
    "admin.stats.summary": (
        "<b>👥 用户统计</b>\n"
        "用户总数 <b>{users}</b> · 已托管用户 <b>{active}</b>\n"
        "托管账号 <b>{accounts}</b> · 在线 <b>{online}</b> · 离线 <b>{offline}</b> · 已防护 <b>{protected}</b>"
    ),
    "admin.stats.empty": "暂无用户数据",
    "admin.stats.unknown_user": "未记录昵称",
    "admin.stats.col.accounts": "📱 托管",
    "admin.stats.col.online": "🟢 在线",
    "admin.stats.col.offline": "⚪ 离线",
    "admin.stats.col.protected": "🛡 防护",
    "admin.stats.footer": "<i>仅管理员可见 · 按托管数量排序 · 第 {page}/{pages} 页</i>",
    "admin.stats.refresh": "刷新",
    "admin.panel.orders": "订单中心",
    "admin.panel.user_search": "用户搜索",
    "admin.panel.grant": "发放订阅",
    "admin.panel.delete": "删除订阅",
    "admin.panel.subscribers": "订阅用户",
    "admin.panel.config": "方案设置",
    "admin.panel.report": "运营报表",
    "admin.panel.audit": "审计日志",
    "admin.panel.reminders": "提醒设置",
    "admin.panel.refresh": "刷新数据",
    "admin.report.title.1": "今日",
    "admin.report.title.7": "最近 7 日",
    "admin.report.title.30": "最近 30 日",
    "admin.report.text": (
        "📈 运营统计 · {title}\n\n"
        "订阅收入：{revenue}\n"
        "新增付费用户：{new_paid_users} 人\n\n"
        "统计起点：{start_time}\n"
        "更新时间：{end_time}"
    ),
    "admin.report.tab.1": "今日",
    "admin.report.tab.7": "7 日",
    "admin.report.tab.30": "30 日",
    "admin.order.category.review": "🚨 待处理",
    "admin.order.category.active": "⏳ 处理中",
    "admin.order.category.completed": "✅ 已完成",
    "admin.order.category.closed": "⌛ 已关闭",
    "admin.order.category.all": "📋 全部",
    "admin.order.tab.review": "待处理",
    "admin.order.tab.active": "处理中",
    "admin.order.tab.completed": "已完成",
    "admin.order.tab.closed": "已关闭",
    "admin.order.tab.all": "全部",
    "admin.order.search_button": "搜索",
    "admin.order.list": "{title}订单\n\n共 {total} 条 · 第 {page}/{pages} 页{suffix}",
    "admin.order.search_suffix": "\n搜索条件：精确匹配",
    "admin.order.search_prompt": "🔎 搜索订单\n\n请输入完整订单号、unique_id 或用户 ID：",
    "admin.order.search_result": "🔎 订单搜索\n\n共 {count} 条",
    "admin.order.not_found": "订单不存在",
    "admin.order.detail": (
        "🧾 订单详情\n\n"
        "订单号：{order_id}\n状态：{status}\n用户 ID：{user_id}\n类型：{order_type}\n"
        "金额：{amount} {coin}\n套餐：{plan}\n周期：{days} 天\n"
        "创建时间：{created}\n验证时间：{verified}\n发放时间：{fulfilled}"
    ),
    "admin.order.legacy_notice": "📦 遗留 VIP 订单，仅供查看，不能查单或重试。",
    "admin.order.reason": "异常原因：{reason}",
    "admin.order.retry_failures": "自动重试失败次数：{count}",
    "admin.order.next_check": "下次检查：{time}",
    "admin.order.recheck": "重新查单",
    "admin.order.retry": "重试发放",
    "admin.order.checking": "正在向支付平台查单…",
    "admin.order.check_audit_warning": "⚠️ 查单已执行，但审计记录失败。",
    "admin.order.state_changed": "订单状态已变化，请刷新",
    "admin.order.retry_prompt": (
        "⚠️ 确认重试发放\n\n订单：{order_id}\n用户：{user_id}\n\n"
        "仅会按原始订单快照重试，不会绕过状态校验。"
    ),
    "admin.order.confirm_retry": "确认重试",
    "admin.order.retrying": "正在重试发放…",
    "admin.order.retry_audit_warning": "⚠️ 发放已执行，但审计记录失败。",
    "admin.order.status.legacy": "📦 遗留订单",
    "admin.order.status.completed": "✅ 已完成",
    "admin.order.status.review": "🚨 待处理",
    "admin.order.status.pending": "⏳ 待支付",
    "admin.order.status.expired": "⌛ 已过期",
    "admin.order.status.cancelled": "🚫 已取消",
    "admin.user.no_match": "📭 未找到匹配用户",
    "admin.user.search_failed": "❌ 搜索失败，请稍后重试",
    "admin.user.search_title": "🔎 用户搜索结果\n\n共 {count} 条{warning}",
    "admin.user.search_audit_warning": "\n\n⚠️ 查询成功，但审计记录失败。",
    "admin.user.search_prompt": "🔎 全局用户搜索\n\n请输入用户 ID、@用户名、显示名称或完整托管手机号：",
    "admin.user.search_expired": "搜索结果已失效，请重新搜索",
    "admin.user.fallback_name": "用户 {user_id}",
    "admin.user.detail": (
        "👤 用户详情\n\n名称：{name}\n用户名：{username}\n用户 ID：{user_id}\n"
        "身份：{role}\n套餐：{plan}\n到期时间：{expires_at}\n"
        "托管配额：{quota}\n托管使用：{used}"
    ),
    "admin.user.role.admin": "管理员",
    "admin.user.role.subscriber": "有效订阅",
    "admin.user.role.regular": "普通/过期用户",
    "admin.user.scheduled": "待生效方案：{plan} / {quota}",
    "admin.user.hosted_accounts": "托管账户：",
    "admin.user.more_accounts": "…另有 {count} 个账户未展开",
    "admin.user.no_accounts": "暂无",
    "admin.user.order_count": "订单记录：共 {count} 笔",
    "admin.user.manage_subscription": "💎 管理订阅",
    "admin.user.grant_subscription": "💎 发放订阅",
    "admin.user.orders_button": "🧾 订单 · {count}",
    "admin.user.account_actions": "⚙️ 账户操作",
    "admin.user.subscription_admin": "管理员无需管理订阅",
    "admin.user.subscription_text": "💎 管理订阅\n\n用户：{user_id}\n状态：{status}\n套餐：{plan}\n到期：{expires_at}",
    "admin.user.subscription_active": "有效",
    "admin.user.subscription_expired": "已过期",
    "admin.user.extend_subscription": "延期 / 变更订阅",
    "admin.user.delete_subscription": "⚠️ 删除订阅",
    "admin.user.accounts_text": "⚙️ 账户操作\n\n用户：{user_id}\n运行中：{running} 个\n可恢复：{resumable} 个",
    "admin.user.reload": "🔄 重连运行账户",
    "admin.user.resume": "▶️ 恢复已选托管账户",
    "admin.user.suspend": "⚠️ 停用全部运行账户",
    "admin.user.choose_plan": "💎 为用户 {user_id} 选择订阅方案：",
    "admin.user.days_prompt": "请输入订阅天数：",
    "admin.user.plus_days_prompt": "\n可选格式：天数 Plus总配额，例如 <code>30 15</code>。",
    "admin.user.no_subscription": "该用户没有可删除的订阅",
    "admin.user.delete_confirm": (
        "⚠️ 确认删除订阅\n\n用户：{user_id}\n套餐：{plan}\n到期：{expires_at}\n\n"
        "确认后会停用运行账户，但保留账号资料和 session 文件。"
    ),
    "admin.user.reconnecting": "正在重连…",
    "admin.user.reload_failed": "❌ 重连运行账户失败。",
    "admin.user.reload_done": "✅ 重载完成：共 {total}，成功 {success}，失败 {failed}。",
    "admin.user.suspend_confirm": (
        "⚠️ 确认停用全部运行账户\n\n用户：{user_id}\n运行账户：{count} 个\n\n"
        "session 文件不会删除，可稍后恢复。"
    ),
    "admin.user.resuming": "正在恢复…",
    "admin.user.resume_failed": "❌ 恢复账户失败。",
    "admin.user.resume_done": "✅ 已恢复 {count} 个已选账户。",
    "admin.user.orders_text": "🧾 用户 {user_id} 的订单\n\n共 {total} 条 · 第 {page}/{pages} 页",
    "admin.account.status.alive": "正常",
    "admin.account.status.frozen": "冻结",
    "admin.account.status.online": "在线",
    "admin.account.status.offline": "离线",
    "admin.account.status.unknown": "未知",
    "admin.subscription.no_subscription": "无订阅",
    "admin.subscription.current": "{plan} / 到期 {expires_at}",
    "admin.subscription.grant_confirm": (
        "⚠️ 确认订阅变更\n\n用户：{user_id}\n变更前：{current}\n"
        "变更后：{plan} / {days} 天 / {quota}\n\n确认后才会写入订阅数据。"
    ),
    "admin.subscription.changed": "✅ 订阅变更已完成。",
    "admin.subscription.deleted": "✅ 订阅已删除，并停用 {count} 个运行账户。",
    "admin.subscription.accounts_suspended": "✅ 已停用 {count} 个运行账户，session 文件仍保留。",
    "admin.subscription.input_invalid": "❌ 输入无效：{error}",
    "admin.subscription.retry_input": "❌ 参数无效：{error}\n\n请重新输入。",
    "admin.subscription.error.days_or_plus_quota": "请输入天数，Plus 可额外输入总配额",
    "admin.subscription.help_grant": (
        "🎁 尊享订阅 · 权益发放\n\n<code>/sub 用户ID go 天数</code>\n"
        "<code>/sub 用户ID plus 天数 [总配额]</code>\n<code>/sub 用户ID pro 天数</code>\n\n"
        "天数按自然日计算；Plus 未填写总配额时使用方案默认配额。"
    ),
    "admin.subscription.sub_format": "❌ 格式：/sub 用户ID go|plus|pro 天数 [Plus总配额]",
    "admin.subscription.invalid_params": "❌ 参数无效：{error}",
    "admin.subscription.error.user_id_positive": "用户ID必须大于 0",
    "admin.subscription.error.admin_unlimited": "管理员已拥有无限托管权限",
    "admin.subscription.error.plan": "套餐必须是 go、plus 或 pro",
    "admin.subscription.error.days_positive": "天数必须大于 0",
    "admin.subscription.error.days_range": "天数超出可支持的日期范围",
    "admin.subscription.error.plus_args": "Plus 参数过多",
    "admin.subscription.error.quota_not_allowed": "{plan} 不接受配额参数",
    "admin.subscription.delsub_format": "❌ 格式：/delsub 用户ID",
    "admin.subscription.error.delete_admin": "不能删除管理员权限",
    "admin.subscription.nothing_to_delete": "ℹ️ 用户 <code>{user_id}</code> 当前没有可删除的订阅。",
    "admin.subscription.delete_command_confirm": (
        "⚠️ 确认删除订阅\n\n用户：{user_id}\n当前套餐：{plan}\n到期时间：{expires_at}\n\n"
        "确认后将删除订阅并停用运行账户；账号资料与 session 文件会保留。"
    ),
    "admin.subscription.help_delete": (
        "🗑 删除订阅\n\n<code>/delsub 用户ID</code>\n\n"
        "删除后会立即停用该用户运行中的托管账户，但保留账号资料与 session 文件。"
    ),
    "admin.subscription.list_empty": "📭 暂无订阅用户",
    "admin.subscription.list_text": "⭐ 订阅用户列表\n\n点击条目查看用户详情。\n共 {count} 个有效订阅用户",
    "admin.subscription.hosted_label": "托管:{count}",
    "admin.config.field.go_price": "GO 价格（USDT）",
    "admin.config.field.go_quota": "GO 席位",
    "admin.config.field.plus_price": "PLUS 价格（USDT）",
    "admin.config.field.plus_quota": "PLUS 基础席位",
    "admin.config.field.plus_addon_price": "PLUS 加席单价（USDT）",
    "admin.config.field.plus_min_addon": "PLUS 最低加席数",
    "admin.config.field.pro_price": "PRO 价格（USDT）",
    "admin.config.field.discount_90": "90 天折扣（%）",
    "admin.config.field.discount_180": "180 天折扣（%）",
    "admin.config.field.discount_365": "365 天折扣（%）",
    "admin.config.long_discounts": "长期折扣",
    "admin.config.prompt": "{prefix}✏️ 修改{target}\n\n第 {index}/{total} 项：请输入{label}\n当前值：{current}\n例如：<code>{example}</code>",
    "admin.config.error.positive_integer": "请输入正整数",
    "admin.config.error.gt_zero": "数值必须大于 0",
    "admin.config.error.valid_number": "请输入有效数字",
    "admin.config.error.discount_range": "折扣必须大于等于 0 且小于 100",
    "admin.config.plan.go": "GO：{price} USDT，{quota} 席",
    "admin.config.plan.plus": "PLUS：{price} USDT，{quota} 席\n加席：{addon_price} USDT / 席，至少加 {min_addon} 席",
    "admin.config.plan.pro": "PRO：{price} USDT，无限席",
    "admin.config.discount_item": "{days} 天 {percent}%",
    "admin.config.preview": "⚠️ 确认配置修改\n\n修改前\n{before}\n\n修改后\n{after}\n\n确认后仅影响新订单。",
    "admin.config.expired": "配置已过期，请重新开始",
    "admin.config.expired_notice": "⌛ 配置已过期，未保存任何修改。",
    "admin.config.invalid": "配置已失效，请重新开始",
    "admin.config.changed": "配置已被其他管理员修改",
    "admin.config.changed_notice": "⚠️ 当前配置已变化，请重新填写。",
    "admin.config.save_failed": "保存失败",
    "admin.config.save_failed_notice": "❌ 保存失败，原配置保持不变。",
    "admin.config.saved": "保存成功",
    "admin.config.saved_notice": "✅ 配置已保存，仅影响新订单。",
    "admin.config.audit_warning": "\n⚠️ 审计记录失败。",
    "admin.config.reenter": "重新填写",
    "admin.config.state_invalid_notice": "⌛ 配置状态已失效，请重新开始。",
    "admin.config.text": (
        "{notice}⚙️ 订阅方案配置\n\n当前价格（30 天）\n"
        "🥉 GO：{go_price} USDT，{go_quota} 席\n"
        "🥈 PLUS：{plus_price} USDT，{plus_quota} 席\n"
        "加席：{addon_price} USDT / 席，至少加 {min_addon} 席\n"
        "🥇 PRO：{pro_price} USDT，无限席\n\n长期折扣\nGO：无折扣\n"
        "PLUS / PRO：90 天 {discount_90}%，180 天 {discount_180}%，365 天 {discount_365}%\n\n"
        "仅影响新订单。"
    ),
    "admin.config.edit_go": "修改 GO",
    "admin.config.edit_plus": "修改 PLUS",
    "admin.config.edit_pro": "修改 PRO",
    "admin.config.edit_discounts": "修改长期折扣",
    "admin.reminder.text": "⏰ 到期提醒设置\n\n当前设置: 提前 {days} 天提醒\n即将到期用户: {count} 人\n\n请选择提醒天数:",
    "admin.reminder.option": "提前{days}天提醒",
    "admin.reminder.saved": "✅ 已设置提前 {days} 天提醒",
    "admin.reminder.failed": "❌ 设置失败",
    "admin.reminder.hub": "⏰ 提醒设置\n\n请选择要配置的提醒类型：",
    "admin.reminder.expiry_button": "订阅到期提醒",
    "admin.reminder.login_unlock_button": "登录解限提醒",
    "admin.login_unlock.text": "⏳ 登录解限提醒设置\n\n当前提醒次数：{count}\n当前节点：{schedule}\n\n请选择新的提醒次数（1–5 次）：",
    "admin.login_unlock.prompt": "⏳ 设置登录解限提醒\n\n请输入 <b>{count}</b> 个时间节点，按距离解限最远到最近排列。\n\n示例：<code>60m 10m 30s</code>\n• 输入数量必须与提醒次数一致\n• 除最后一项外只能使用分钟 <code>m</code>\n• 最后一项可使用分钟 <code>m</code> 或 1–59 秒 <code>s</code>\n• 分钟范围为 1–43200",
    "admin.login_unlock.invalid": "❌ 配置无效：{error}\n\n请重新输入 {count} 个时间节点，例如：<code>60m 10m 30s</code>",
    "admin.login_unlock.error.count": "提醒次数必须为 1–5",
    "admin.login_unlock.error.item_count": "输入项数量与提醒次数不一致",
    "admin.login_unlock.error.format": "每项必须使用数字加 m 或 s",
    "admin.login_unlock.error.range": "时间必须大于零",
    "admin.login_unlock.error.seconds_last": "只有最后一个最近节点可以使用秒",
    "admin.login_unlock.error.seconds_range": "秒数必须为 1–59",
    "admin.login_unlock.error.minutes_range": "分钟数必须为 1–43200",
    "admin.login_unlock.error.descending": "时间节点必须互不重复并严格递减",
    "admin.login_unlock.save_failed": "❌ 登录解限提醒配置保存失败，原配置未改变。",
    "admin.login_unlock.saved": "✅ 已设置 {count} 次登录解限提醒：{schedule}",
    "admin.login_unlock.recalculate_warning": "\n⚠️ 配置已保存，但现有监听未能立即重算，将由后台任务重试。",
    "admin.audit.title": "🧾 管理操作审计{filter}\n\n共 {total} 条 · 第 {page}/{pages} 页",
    "admin.audit.filtered": " · 已筛选",
    "admin.audit.filter": "筛选",
    "admin.audit.clear": "清除筛选",
    "admin.audit.download": "下载日志",
    "admin.accounts.list_title": "托管账号管理\n\n托管账号：{total} 个\n在线：{online} 个\n第 {page}/{pages} 页\n\n点击账号查看详情并执行操作。",
    "admin.accounts.detail": "账号：{phone}\n所属用户：{owner}\n运行状态：{status}\n账号防护：{protection}\n\n请选择操作：",
    "admin.accounts.status.online": "在线",
    "admin.accounts.status.offline": "离线",
    "admin.accounts.protection.on": "已开启",
    "admin.accounts.protection.off": "未开启",
    "admin.accounts.kick_button": "🚪 踢出其他设备",
    "admin.accounts.logout_button": "🗑 注销账号",
    "admin.accounts.kick_confirm": "⚠️ 确认踢出其他设备？\n\n账号：{phone}\n所属用户：{owner}\n将下线该账号除托管会话外的所有其他设备。",
    "admin.accounts.logout_confirm": "⛔ 确认注销账号？\n\n账号：{phone}\n所属用户：{owner}\n注销会永久删除该 Telegram 账号并清理本地 Session，无法恢复。",
    "admin.accounts.not_found": "账号不存在或已被移除。",
    "admin.audit.filter_prompt": (
        "🔎 筛选审计日志\n\n"
        "输入：管理员:ID、动作:名称、目标:ID\n"
        "例如：动作:重新查单\n\n"
        "多个条件用空格分隔，也可直接输入动作名称。"
    ),
    "admin.audit.filter_result": "🧾 审计筛选结果\n\n共 {count} 条",
    "admin.audit.not_found": "审计记录不存在",
    "admin.audit.detail_title": "🧾 审计详情",
    "admin.audit.entry": (
        "记录 {index}\n时间：{timestamp}\n管理员 ID：{admin_id}\n动作：{action}\n"
        "目标类型：{target_type}\n目标 ID：{target_id}\n结果：{result}\n"
        "修改前：{before}\n修改后：{after}\n元数据：{metadata}\n错误：{error}"
    ),
    "admin.audit.no_logs": "暂无审计日志",
    "admin.audit.sending": "正在发送审计日志…",
    "admin.audit.caption": "管理员审计日志（最近 180 天）",
    "admin.audit.sent_warning": "⚠️ 文件已发送，但审计记录失败。",
    "admin.audit.send_failed": "❌ 审计日志发送失败",
    "admin.audit.result.attempt": "尝试",
    "admin.audit.result.success": "成功",
    "admin.audit.result.failed": "失败",
    "admin.audit.result.cancelled": "已取消",
    "admin.audit.target.user": "用户",
    "admin.audit.target.order": "订单",
    "admin.audit.target.audit": "审计",
    "admin.audit.target.system": "系统",
    "admin.audit.target.system_setting": "系统设置",
    "admin.audit.target.subscription_catalog": "订阅方案",
    "admin.audit.target.subscription_periods": "订阅周期",
    "admin.audit.action.user.search": "搜索用户",
    "admin.audit.action.user.detail": "查看用户详情",
    "admin.audit.action.order.list": "查看订单列表",
    "admin.audit.action.order.search": "搜索订单",
    "admin.audit.action.order.detail": "查看订单详情",
    "admin.audit.action.order.recheck": "重新查单",
    "admin.audit.action.order.retry_fulfillment": "重试发放",
    "admin.audit.action.subscription.grant": "发放订阅",
    "admin.audit.action.subscription.delete": "删除订阅",
    "admin.audit.action.accounts.reload": "重连账户",
    "admin.audit.action.accounts.resume": "恢复账户",
    "admin.audit.action.accounts.suspend": "停用账户",
    "admin.audit.action.audit.download": "下载审计日志",
    "admin.audit.action.config.expiry_reminder_set": "设置到期提醒",
    "admin.audit.action.config.login_unlock_reminder_schedule_set": "设置登录解限提醒",
    "admin.audit.action.config.subscription_catalog_set": "修改订阅方案",
    "admin.audit.action.config.subscription_discounts_set": "修改长期折扣",
    "admin.reason.paid_order_validation_failed": "平台显示已支付，但订单字段校验失败",
    "admin.reason.subscription_state_changed": "差价升级的源订阅状态已发生变化",
    "admin.reason.fulfillment_failed": "支付已确认，但权益发放失败",
    "admin.reason.local_order_save_failed": "支付链接已创建，但本地订单保存失败",
    "admin.notification.startup": (
        "🛡 𝑨𝒏𝒕𝒊𝒍𝒐𝒈𝒊𝒏 系统已完成初始化\n\n安全矩阵部署完成。\n"
        "监控核心节点运行正常。\n风险识别模块已激活。\n\n当前状态：STABLE\n防护等级：FULL PROTECTION"
    ),
    "admin.notification.new_subscription": (
        "💎 新订阅开通\n\n用户 ID：<code>{user_id}</code>\n订阅方案：{plan}\n{seat_line}"
        "订阅周期：{days} 天\n实付金额：{amount} {coin}\n订单编号：<code>{order_id}</code>"
    ),
    "admin.notification.plan": "{badge} {plan}{custom}",
    "admin.notification.plan_name.go": "GO · 轻享方案",
    "admin.notification.plan_name.plus": "PLUS · 进阶方案",
    "admin.notification.plan_name.pro": "PRO · 尊享方案",
    "admin.notification.custom_plan_suffix": " · 专属席位",
    "admin.notification.custom_seats": "专属席位：{quota} 席\n",
    "admin.notification.order_exception": (
        "🚨 支付异常订单\n\n异常原因：{reason}\n用户 ID：<code>{user_id}</code>\n"
        "订单类型：{order_type}\n订单金额：{amount} {coin}\n订单状态：{status}\n"
        "订单编号：<code>{order_id}</code>\n\n请先通过支付平台核实订单，不要直接发放权益。"
    ),
}


ADMIN_EN: Dict[str, str] = {
    "admin.access_denied": "❌ You are not an administrator.",
    "admin.main.entry": "Admin panel",
    "admin.common.unknown": "Unknown",
    "admin.common.none": "None",
    "admin.common.unlimited": "Unlimited",
    "admin.common.seats": "{count} seats",
    "admin.common.audit_warning": "⚠️ The operation completed, but the audit entry could not be saved.",
    "admin.common.query_audit_warning": "⚠️ The query succeeded, but the audit entry could not be saved.",
    "admin.common.cancel": "Cancel",
    "admin.common.confirm": "Confirm",
    "admin.common.save": "Save",
    "admin.common.cancelled": "Cancelled",
    "admin.common.cancelled_text": "The operation was cancelled.",
    "admin.common.expired_or_processed": "This operation expired or was already processed.",
    "admin.common.confirm_expired": "This confirmation expired.",
    "admin.common.state_changed": "The user state changed. Start the operation again.",
    "admin.common.running": "Processing…",
    "admin.common.failed_safe": "❌ The operation failed and no safe change was completed.",
    "admin.common.payment_unavailable": "The payment system is not initialized.",
    "admin.panel.text": (
        "Free community admin console\n\n"
        "Open the statistics table to review user and account data.\n"
        "All features are free; no paid plans, top-ups, or renewals.\n\n"
        "🕒 Updated: {updated_at}"
    ),
    "admin.stats.summary": (
        "<b>👥 User statistics</b>\n"
        "Users <b>{users}</b> · With hosted accounts <b>{active}</b>\n"
        "Hosted <b>{accounts}</b> · Online <b>{online}</b> · Offline <b>{offline}</b> · Protected <b>{protected}</b>"
    ),
    "admin.stats.empty": "No user data yet",
    "admin.stats.unknown_user": "Name not recorded",
    "admin.stats.col.accounts": "📱 Hosted",
    "admin.stats.col.online": "🟢 Online",
    "admin.stats.col.offline": "⚪ Offline",
    "admin.stats.col.protected": "🛡 Protected",
    "admin.stats.footer": "<i>Admins only · Sorted by hosted accounts · Page {page}/{pages}</i>",
    "admin.stats.refresh": "Refresh",
    "admin.panel.orders": "Orders",
    "admin.panel.user_search": "User search",
    "admin.panel.grant": "Grant subscription",
    "admin.panel.delete": "Delete subscription",
    "admin.panel.subscribers": "Subscribers",
    "admin.panel.config": "Plan settings",
    "admin.panel.report": "Reports",
    "admin.panel.audit": "Audit log",
    "admin.panel.reminders": "Reminder settings",
    "admin.panel.refresh": "Refresh",
    "admin.report.title.1": "Today",
    "admin.report.title.7": "Last 7 days",
    "admin.report.title.30": "Last 30 days",
    "admin.report.text": "📈 Operations · {title}\n\nSubscription revenue: {revenue}\nNew paying users: {new_paid_users}\n\nFrom: {start_time}\nUpdated: {end_time}",
    "admin.report.tab.1": "Today",
    "admin.report.tab.7": "7 days",
    "admin.report.tab.30": "30 days",
    "admin.order.category.review": "🚨 Needs attention",
    "admin.order.category.active": "⏳ In progress",
    "admin.order.category.completed": "✅ Completed",
    "admin.order.category.closed": "⌛ Closed",
    "admin.order.category.all": "📋 All",
    "admin.order.tab.review": "Attention",
    "admin.order.tab.active": "Active",
    "admin.order.tab.completed": "Completed",
    "admin.order.tab.closed": "Closed",
    "admin.order.tab.all": "All",
    "admin.order.search_button": "Search",
    "admin.order.list": "{title} orders\n\n{total} total · Page {page}/{pages}{suffix}",
    "admin.order.search_suffix": "\nFilter: exact match",
    "admin.order.search_prompt": "🔎 Search orders\n\nSend a full order ID, unique_id, or user ID:",
    "admin.order.search_result": "🔎 Order search\n\n{count} found",
    "admin.order.not_found": "Order not found.",
    "admin.order.detail": "🧾 Order details\n\nOrder ID: {order_id}\nStatus: {status}\nUser ID: {user_id}\nType: {order_type}\nAmount: {amount} {coin}\nPlan: {plan}\nPeriod: {days} days\nCreated: {created}\nVerified: {verified}\nFulfilled: {fulfilled}",
    "admin.order.legacy_notice": "📦 Legacy VIP order. It is read-only and cannot be checked or retried.",
    "admin.order.reason": "Issue: {reason}",
    "admin.order.retry_failures": "Automatic retry failures: {count}",
    "admin.order.next_check": "Next check: {time}",
    "admin.order.recheck": "Check again",
    "admin.order.retry": "Retry fulfillment",
    "admin.order.checking": "Checking the payment platform…",
    "admin.order.check_audit_warning": "⚠️ The order was checked, but the audit entry could not be saved.",
    "admin.order.state_changed": "The order state changed. Refresh and try again.",
    "admin.order.retry_prompt": "⚠️ Confirm fulfillment retry\n\nOrder: {order_id}\nUser: {user_id}\n\nThis retries the original order snapshot and does not bypass state validation.",
    "admin.order.confirm_retry": "Confirm retry",
    "admin.order.retrying": "Retrying fulfillment…",
    "admin.order.retry_audit_warning": "⚠️ Fulfillment was retried, but the audit entry could not be saved.",
    "admin.order.status.legacy": "📦 Legacy",
    "admin.order.status.completed": "✅ Completed",
    "admin.order.status.review": "🚨 Needs attention",
    "admin.order.status.pending": "⏳ Awaiting payment",
    "admin.order.status.expired": "⌛ Expired",
    "admin.order.status.cancelled": "🚫 Cancelled",
    "admin.user.no_match": "📭 No matching users found.",
    "admin.user.search_failed": "❌ Search failed. Try again later.",
    "admin.user.search_title": "🔎 User search results\n\n{count} found{warning}",
    "admin.user.search_audit_warning": "\n\n⚠️ Search succeeded, but the audit entry could not be saved.",
    "admin.user.search_prompt": "🔎 Global user search\n\nSend a user ID, @username, display name, or full hosted phone number:",
    "admin.user.search_expired": "These search results expired. Search again.",
    "admin.user.fallback_name": "User {user_id}",
    "admin.user.detail": "👤 User details\n\nName: {name}\nUsername: {username}\nUser ID: {user_id}\nRole: {role}\nPlan: {plan}\nExpires: {expires_at}\nHosting quota: {quota}\nHosted accounts: {used}",
    "admin.user.role.admin": "Administrator",
    "admin.user.role.subscriber": "Active subscriber",
    "admin.user.role.regular": "Regular/expired user",
    "admin.user.scheduled": "Scheduled plan: {plan} / {quota}",
    "admin.user.hosted_accounts": "Hosted accounts:",
    "admin.user.more_accounts": "…{count} more accounts not shown",
    "admin.user.no_accounts": "None",
    "admin.user.order_count": "Order history: {count} total",
    "admin.user.manage_subscription": "💎 Manage subscription",
    "admin.user.grant_subscription": "💎 Grant subscription",
    "admin.user.orders_button": "🧾 Orders · {count}",
    "admin.user.account_actions": "⚙️ Account actions",
    "admin.user.subscription_admin": "Administrators do not need a subscription.",
    "admin.user.subscription_text": "💎 Manage subscription\n\nUser: {user_id}\nStatus: {status}\nPlan: {plan}\nExpires: {expires_at}",
    "admin.user.subscription_active": "Active",
    "admin.user.subscription_expired": "Expired",
    "admin.user.extend_subscription": "Extend / change subscription",
    "admin.user.delete_subscription": "⚠️ Delete subscription",
    "admin.user.accounts_text": "⚙️ Account actions\n\nUser: {user_id}\nRunning: {running}\nAvailable to resume: {resumable}",
    "admin.user.reload": "🔄 Reconnect running accounts",
    "admin.user.resume": "▶️ Resume selected accounts",
    "admin.user.suspend": "⚠️ Suspend all running accounts",
    "admin.user.choose_plan": "💎 Select a subscription plan for user {user_id}:",
    "admin.user.days_prompt": "Send the subscription duration in days:",
    "admin.user.plus_days_prompt": "\nOptional format: days Plus-total-quota, for example <code>30 15</code>.",
    "admin.user.no_subscription": "This user has no subscription to delete.",
    "admin.user.delete_confirm": "⚠️ Confirm subscription deletion\n\nUser: {user_id}\nPlan: {plan}\nExpires: {expires_at}\n\nRunning accounts will be suspended. Account data and session files will be kept.",
    "admin.user.reconnecting": "Reconnecting…",
    "admin.user.reload_failed": "❌ Failed to reconnect the running accounts.",
    "admin.user.reload_done": "✅ Reload complete: {total} total, {success} succeeded, {failed} failed.",
    "admin.user.suspend_confirm": "⚠️ Confirm suspension of all running accounts\n\nUser: {user_id}\nRunning accounts: {count}\n\nSession files will be kept and can be resumed later.",
    "admin.user.resuming": "Resuming…",
    "admin.user.resume_failed": "❌ Failed to resume accounts.",
    "admin.user.resume_done": "✅ Resumed {count} selected accounts.",
    "admin.user.orders_text": "🧾 Orders for user {user_id}\n\n{total} total · Page {page}/{pages}",
    "admin.account.status.alive": "Healthy",
    "admin.account.status.frozen": "Frozen",
    "admin.account.status.online": "Online",
    "admin.account.status.offline": "Offline",
    "admin.account.status.unknown": "Unknown",
    "admin.subscription.no_subscription": "No subscription",
    "admin.subscription.current": "{plan} / expires {expires_at}",
    "admin.subscription.grant_confirm": "⚠️ Confirm subscription change\n\nUser: {user_id}\nCurrent subscription: {current}\nNew subscription: {plan}\nPeriod: {days} days\nHosting quota: {quota}",
    "admin.subscription.changed": "✅ Subscription updated.",
    "admin.subscription.deleted": "✅ Subscription deleted and {count} running accounts suspended.",
    "admin.subscription.accounts_suspended": "✅ Suspended {count} running accounts. Session files were kept.",
    "admin.subscription.input_invalid": "❌ Invalid input: {error}",
    "admin.subscription.retry_input": "❌ Invalid parameters: {error}\n\nTry again.",
    "admin.subscription.error.days_or_plus_quota": "Send the number of days. Plus may also include a total quota.",
    "admin.subscription.help_grant": "🎁 Grant subscription\n\n<code>/sub user_id go days</code>\n<code>/sub user_id plus days [total_quota]</code>\n<code>/sub user_id pro days</code>\n\nDays are calendar days. Plus uses the default quota when total_quota is omitted.",
    "admin.subscription.sub_format": "❌ Format: /sub user_id go|plus|pro days [Plus-total-quota]",
    "admin.subscription.invalid_params": "❌ Invalid parameters: {error}",
    "admin.subscription.error.user_id_positive": "User ID must be greater than 0.",
    "admin.subscription.error.admin_unlimited": "Administrators already have unlimited hosting access.",
    "admin.subscription.error.plan": "Plan must be go, plus, or pro.",
    "admin.subscription.error.days_positive": "Days must be greater than 0.",
    "admin.subscription.error.days_range": "The duration is outside the supported date range.",
    "admin.subscription.error.plus_args": "Too many Plus parameters.",
    "admin.subscription.error.quota_not_allowed": "{plan} does not accept a quota parameter.",
    "admin.subscription.delsub_format": "❌ Format: /delsub user_id",
    "admin.subscription.error.delete_admin": "Administrator access cannot be deleted.",
    "admin.subscription.nothing_to_delete": "ℹ️ User <code>{user_id}</code> has no subscription to delete.",
    "admin.subscription.delete_command_confirm": "⚠️ Confirm subscription deletion\n\nUser: {user_id}\nCurrent plan: {plan}\nExpires: {expires_at}\n\nThe subscription will be deleted and running accounts suspended. Account data and session files will be kept.",
    "admin.subscription.help_delete": "🗑 Delete subscription\n\n<code>/delsub user_id</code>\n\nRunning hosted accounts are suspended immediately. Account data and session files are kept.",
    "admin.subscription.list_empty": "📭 No active subscribers.",
    "admin.subscription.list_text": "⭐ Subscribers\n\nSelect an entry to view user details.\n{count} active subscribers",
    "admin.subscription.hosted_label": "Hosted:{count}",
    "admin.config.field.go_price": "GO price (USDT)",
    "admin.config.field.go_quota": "GO seats",
    "admin.config.field.plus_price": "PLUS price (USDT)",
    "admin.config.field.plus_quota": "PLUS base seats",
    "admin.config.field.plus_addon_price": "PLUS add-on price (USDT)",
    "admin.config.field.plus_min_addon": "PLUS minimum add-on seats",
    "admin.config.field.pro_price": "PRO price (USDT)",
    "admin.config.field.discount_90": "90-day discount (%)",
    "admin.config.field.discount_180": "180-day discount (%)",
    "admin.config.field.discount_365": "365-day discount (%)",
    "admin.config.long_discounts": "long-term discounts",
    "admin.config.prompt": "{prefix}✏️ Edit {target}\n\nItem {index}/{total}: send {label}\nCurrent value: {current}\nExample: <code>{example}</code>",
    "admin.config.error.positive_integer": "Enter a positive integer.",
    "admin.config.error.gt_zero": "The value must be greater than 0.",
    "admin.config.error.valid_number": "Enter a valid number.",
    "admin.config.error.discount_range": "The discount must be at least 0 and less than 100.",
    "admin.config.plan.go": "GO: {price} USDT, {quota} seats",
    "admin.config.plan.plus": "PLUS: {price} USDT, {quota} seats\nAdd-ons: {addon_price} USDT per seat, minimum {min_addon} seats",
    "admin.config.plan.pro": "PRO: {price} USDT, unlimited seats",
    "admin.config.discount_item": "{days} days {percent}%",
    "admin.config.preview": "⚠️ Confirm configuration change\n\nBefore\n{before}\n\nAfter\n{after}\n\nOnly new orders are affected.",
    "admin.config.expired": "This configuration session expired. Start again.",
    "admin.config.expired_notice": "⌛ Configuration expired. No changes were saved.",
    "admin.config.invalid": "This configuration session is no longer valid. Start again.",
    "admin.config.changed": "Another administrator changed this configuration.",
    "admin.config.changed_notice": "⚠️ The current configuration changed. Enter the values again.",
    "admin.config.save_failed": "Save failed.",
    "admin.config.save_failed_notice": "❌ Save failed. The previous configuration is unchanged.",
    "admin.config.saved": "Saved.",
    "admin.config.saved_notice": "✅ Configuration saved. Only new orders are affected.",
    "admin.config.audit_warning": "\n⚠️ The audit entry could not be saved.",
    "admin.config.reenter": "Enter again",
    "admin.config.state_invalid_notice": "⌛ This configuration state is no longer valid. Start again.",
    "admin.config.text": "{notice}⚙️ Subscription plan settings\n\nCurrent prices (30 days)\n🥉 GO: {go_price} USDT, {go_quota} seats\n🥈 PLUS: {plus_price} USDT, {plus_quota} seats\nAdd-ons: {addon_price} USDT per seat, minimum {min_addon} seats\n🥇 PRO: {pro_price} USDT, unlimited seats\n\nLong-term discounts\nGO: no discount\nPLUS / PRO: 90 days {discount_90}%, 180 days {discount_180}%, 365 days {discount_365}%\n\nOnly new orders are affected.",
    "admin.config.edit_go": "Edit GO",
    "admin.config.edit_plus": "Edit PLUS",
    "admin.config.edit_pro": "Edit PRO",
    "admin.config.edit_discounts": "Edit discounts",
    "admin.reminder.text": "⏰ Expiry reminders\n\nCurrent setting: {days} days before expiry\nUsers nearing expiry: {count}\n\nSelect the reminder lead time:",
    "admin.reminder.option": "{days} days before",
    "admin.reminder.saved": "✅ Reminder set to {days} days before expiry.",
    "admin.reminder.failed": "❌ Failed to update the reminder.",
    "admin.reminder.hub": "⏰ Reminder settings\n\nChoose the reminder type to configure:",
    "admin.reminder.expiry_button": "Subscription expiry reminders",
    "admin.reminder.login_unlock_button": "Login unlock alerts",
    "admin.login_unlock.text": "⏳ Login unlock alert settings\n\nCurrent alert count: {count}\nCurrent schedule: {schedule}\n\nChoose a new alert count (1–5):",
    "admin.login_unlock.prompt": "⏳ Configure login unlock alerts\n\nEnter exactly <b>{count}</b> offsets, ordered from furthest to nearest.\n\nExample: <code>60m 10m 30s</code>\n• The item count must match the alert count\n• Only minutes (<code>m</code>) are allowed before the last item\n• The last item may use minutes (<code>m</code>) or 1–59 seconds (<code>s</code>)\n• Minutes must be between 1 and 43200",
    "admin.login_unlock.invalid": "❌ Invalid configuration: {error}\n\nEnter {count} offsets again, for example: <code>60m 10m 30s</code>",
    "admin.login_unlock.error.count": "The alert count must be between 1 and 5",
    "admin.login_unlock.error.item_count": "The number of items does not match the alert count",
    "admin.login_unlock.error.format": "Each item must be a number followed by m or s",
    "admin.login_unlock.error.range": "Every offset must be greater than zero",
    "admin.login_unlock.error.seconds_last": "Only the nearest, last item may use seconds",
    "admin.login_unlock.error.seconds_range": "Seconds must be between 1 and 59",
    "admin.login_unlock.error.minutes_range": "Minutes must be between 1 and 43200",
    "admin.login_unlock.error.descending": "Offsets must be unique and strictly descending",
    "admin.login_unlock.save_failed": "❌ The login unlock alert settings could not be saved. The previous settings were kept.",
    "admin.login_unlock.saved": "✅ Login unlock alerts set to {count}: {schedule}",
    "admin.login_unlock.recalculate_warning": "\n⚠️ Settings were saved, but existing alerts could not be recalculated immediately. The background task will retry.",
    "admin.audit.title": "🧾 Admin audit log{filter}\n\n{total} entries · Page {page}/{pages}",
    "admin.audit.filtered": " · Filtered",
    "admin.audit.filter": "Filter",
    "admin.audit.clear": "Clear filter",
    "admin.audit.download": "Download log",
    "admin.accounts.list_title": "Hosted account console\n\nHosted accounts: {total}\nOnline: {online}\nPage {page}/{pages}\n\nTap an account to view details and act on it.",
    "admin.accounts.detail": "Account: {phone}\nOwner: {owner}\nRuntime: {status}\nProtection: {protection}\n\nChoose an action:",
    "admin.accounts.status.online": "Online",
    "admin.accounts.status.offline": "Offline",
    "admin.accounts.protection.on": "Enabled",
    "admin.accounts.protection.off": "Disabled",
    "admin.accounts.kick_button": "🚪 Sign out other devices",
    "admin.accounts.logout_button": "🗑 Log out account",
    "admin.accounts.kick_confirm": "⚠️ Sign out other devices?\n\nAccount: {phone}\nOwner: {owner}\nAll sessions except the hosted session will be terminated.",
    "admin.accounts.logout_confirm": "⛔ Log out this account?\n\nAccount: {phone}\nOwner: {owner}\nThis permanently deletes the Telegram account and clears the local Session. It cannot be undone.",
    "admin.accounts.not_found": "This account does not exist or was already removed.",
    "admin.audit.filter_prompt": (
        "🔎 Filter audit log\n\n"
        "Enter: admin:ID, action:name, or target:ID\n"
        "Example: action:Check order again\n\n"
        "Separate multiple conditions with spaces, or enter an action name directly."
    ),
    "admin.audit.filter_result": "🧾 Filtered audit results\n\n{count} entries",
    "admin.audit.not_found": "Audit entry not found.",
    "admin.audit.detail_title": "🧾 Audit details",
    "admin.audit.entry": "Entry {index}\nTime: {timestamp}\nAdmin ID: {admin_id}\nAction: {action}\nTarget type: {target_type}\nTarget ID: {target_id}\nResult: {result}\nBefore: {before}\nAfter: {after}\nMetadata: {metadata}\nError: {error}",
    "admin.audit.no_logs": "No audit log is available.",
    "admin.audit.sending": "Sending the audit log…",
    "admin.audit.caption": "Administrator audit log (last 180 days)",
    "admin.audit.sent_warning": "⚠️ The file was sent, but the audit entry could not be saved.",
    "admin.audit.send_failed": "❌ Failed to send the audit log.",
    "admin.audit.result.attempt": "Attempt",
    "admin.audit.result.success": "Success",
    "admin.audit.result.failed": "Failed",
    "admin.audit.result.cancelled": "Cancelled",
    "admin.audit.target.user": "User",
    "admin.audit.target.order": "Order",
    "admin.audit.target.audit": "Audit log",
    "admin.audit.target.system": "System",
    "admin.audit.target.system_setting": "System setting",
    "admin.audit.target.subscription_catalog": "Subscription catalog",
    "admin.audit.target.subscription_periods": "Subscription periods",
    "admin.audit.action.user.search": "Search users",
    "admin.audit.action.user.detail": "View user details",
    "admin.audit.action.order.list": "View orders",
    "admin.audit.action.order.search": "Search orders",
    "admin.audit.action.order.detail": "View order details",
    "admin.audit.action.order.recheck": "Check order again",
    "admin.audit.action.order.retry_fulfillment": "Retry fulfillment",
    "admin.audit.action.subscription.grant": "Grant subscription",
    "admin.audit.action.subscription.delete": "Delete subscription",
    "admin.audit.action.accounts.reload": "Reconnect accounts",
    "admin.audit.action.accounts.resume": "Resume accounts",
    "admin.audit.action.accounts.suspend": "Suspend accounts",
    "admin.audit.action.audit.download": "Download audit log",
    "admin.audit.action.config.expiry_reminder_set": "Set expiry reminder",
    "admin.audit.action.config.login_unlock_reminder_schedule_set": "Set login unlock alerts",
    "admin.audit.action.config.subscription_catalog_set": "Change subscription catalog",
    "admin.audit.action.config.subscription_discounts_set": "Change long-term discounts",
    "admin.reason.paid_order_validation_failed": "The platform reports payment, but order field validation failed.",
    "admin.reason.subscription_state_changed": "The source subscription for this prorated upgrade changed.",
    "admin.reason.fulfillment_failed": "Payment was confirmed, but fulfillment failed.",
    "admin.reason.local_order_save_failed": "The payment link was created, but the local order could not be saved.",
    "admin.notification.startup": "🛡 AntiLogin initialization complete\n\nMonitoring: Active\nProtection: Active",
    "admin.notification.new_subscription": "💎 New subscription\n\nUser ID: <code>{user_id}</code>\nPlan: {plan}\n{seat_line}Period: {days} days\nPaid: {amount} {coin}\nOrder ID: <code>{order_id}</code>",
    "admin.notification.plan": "{badge} {plan}{custom}",
    "admin.notification.plan_name.go": "GO · Starter",
    "admin.notification.plan_name.plus": "PLUS · Advanced",
    "admin.notification.plan_name.pro": "PRO · Premium",
    "admin.notification.custom_plan_suffix": " · Custom seats",
    "admin.notification.custom_seats": "Custom seats: {quota}\n",
    "admin.notification.order_exception": "🚨 Payment order issue\n\nReason: {reason}\nUser ID: <code>{user_id}</code>\nOrder type: {order_type}\nAmount: {amount} {coin}\nStatus: {status}\nOrder ID: <code>{order_id}</code>\n\nVerify the order with the payment platform before granting benefits.",
}


USER_RESULT_ZH: Dict[str, str] = {
    "hosting.clean_result.success": "✅ 清理完成",
    "hosting.clean_result.partial": "⚠️ 部分清理完成",
    "hosting.clean_result.failed": "❌ 清理失败",
    "hosting.clean_result.text": "{status}\n\n账户：{phone}\n清理类型：{action}\n\n删除对话：{chats}\n删除联系人：{contacts}{error_block}",
    "hosting.clean_result.errors": "\n\n问题：\n{errors}",
    "hosting.clean_result.more_errors": "• 另有 {count} 项错误，详见服务日志",
    "hosting.quota_full": "❌ 托管配额已满（已使用 {used} / {quota}）。\n\n请升级订阅、扩容 Plus，或移除不再需要的托管账户。",
    "hosting.no_access": "❌ 无权限",
    "hosting.clean_age": "⏳ 协议创建未满 1 小时，清理功能将在 {wait}后可用",
    "hosting.wait_seconds": "{seconds} 秒",
    "hosting.wait_hours": "{hours} 小时",
    "hosting.wait_minutes": "{minutes} 分钟",
    "hosting.account_healthy": "✅ 账户 <code>{phone}</code> 已在托管中，当前健康检查正常。",
    "hosting.account_busy": "⚠️ 账户 <code>{phone}</code> 的会话文件仍在使用中，请稍后重试。",
    "hosting.account_rechecked": "✅ 账户 <code>{phone}</code> 已在托管中，复核健康检查正常。",
    "hosting.account_existing_offline": "⚠️ 账户 <code>{phone}</code> 已存在，但当前托管连接暂时不可用。",
    "hosting.operation_invalid": "❌ 托管会话已失效，无法执行该操作。\n\n📞 账户：<code>{phone}</code>\n请重新添加该账号或上传新的 <code>.session</code> 文件。",
    "hosting.operation_offline": "❌ 托管会话离线，当前连接暂时不可用，无法执行该操作。\n\n📞 账户：<code>{phone}</code>\n原因：{reason}\n\n系统已保留 session 文件，请稍后重试或手动重新加载。",
    "hosting.session_too_new": "⏳ 当前托管会话创建时间过短，Telegram 暂不允许踢出其他设备。\n\n请稍后重试，或暂时在 Telegram 官方客户端中管理登录设备。",
    "hosting.rate_limited": "⏳ Telegram 请求受限，请 {seconds} 秒后再试",
    "hosting.cooldown": "⏳ 操作过于频繁，请 {seconds} 秒后再试",
    "hosting.code_started": "✅ 已进入获取验证码模式（已临时暂停反登录转发，30 分钟后恢复原状态）",
    "hosting.code_stopped": "✅ 已退出获取验证码模式（已恢复原状态）",
    "hosting.account_deleted": "🗑 {phone} 删除成功！",
    "hosting.sessions_kicked": "✅ 已踢出其他会话（保留当前托管会话）",
    "hosting.clean_timeout_result": "清理任务超过 {seconds} 秒，已停止",
    "hosting.password_reset_wait": "✅ 已发起官方二级密码重置等待期\n\n⏳ 预计解除时间：{time}\n\n到时间后，二级密码会被移除，你就可以在 Telegram 客户端里重新设置新的二级密码。",
    "hosting.password_reset_retry": "⚠️ 当前无法发起重置，请稍后再试\n⏳ 可重试时间：{time}",
    "hosting.password_reset_ok": "✅ 重置请求已处理\n\n如果该号原本有二级密码，Telegram 可能已进入等待期或已完成解除。\n请在 Telegram 客户端的“两步验证”里查看状态。",
    "hosting.password_reset_sent": "✅ 已发送重置请求（请在客户端查看两步验证状态）",
    "hosting.password_change_format": "❌ 格式错误，请输入：旧密码 新密码",
    "hosting.password_changed": "✅ 二级密码修改成功",
    "hosting.password_old_wrong": "❌ 旧二级密码错误，请重新输入",
    "hosting.password_new_empty": "❌ 二级密码不能为空，请重新输入",
    "hosting.password_set": "✅ 二级密码设置成功",
    "hosting.password_already_set": "❌ 当前账号已有二级密码，请选择“修改密码”并输入旧密码",
    "hosting.password_old_empty": "❌ 旧密码不能为空，请重新输入",
    "hosting.password_cleared": "✅ 二级密码已清除",
    "hosting.clean_error.dialogs": "获取对话失败",
    "hosting.clean_error.block_bot": "机器人拉黑失败",
    "hosting.clean_error.delete_chat": "删除对话失败",
    "hosting.clean_error.missing_contacts": "{count} 个联系人缺少用户信息，未能删除",
    "hosting.clean_error.delete_contacts": "删除联系人失败",
    "hosting.clean_error.invalid_type": "无效的清理类型",
    "notify.session_unavailable": "📡 托管连接状态提醒\n\n「{source}」时发现托管账户的连接凭据已失效\n\n📱 账户：{phone}\n🔌 连接状态：已断开\n\n请重新添加该账户，或上传新的 .session 文件来恢复托管。",
    "notify.session_source.startup": "系统启动检查",
    "notify.session_source.manual_reload": "手动重新加载",
    "notify.session_source.connection": "连接状态检查",
    "device.already_expired": "🛡️ 该设备授权已失效，无需重复踢出。",
    "transfer.error.invalid_phone": "❌ 账户格式错误",
    "transfer.error.target_quota": "❌ 接收方托管配额已满",
    "transfer.error.target_duplicate": "❌ 接收方已托管该账户",
    "transfer.error.target_session_exists": "❌ 接收方已存在该账户的 Session",
    "transfer.error.source_session_missing": "❌ 未找到该账户的 Session 文件",
    "transfer.error.journal_failed": "❌ 无法安全创建转移事务，请稍后重试",
    "transfer.error.metadata_failed": "❌ 无法保存转移状态，请稍后重试",
    "transfer.error.rollback_failed": "❌ 自动恢复失败，请立即联系管理员",
    "transfer.error.source_busy": "❌ 当前托管 Session 正在使用中，请稍后重试",
    "transfer.error.move_failed": "❌ 转移失败，原账户已恢复",
    "transfer.error.target_load_failed": "❌ 接收方加载失败，原账户已恢复",
    "transfer.notify_failed": "⚠️ 接收方通知发送失败，但转移已经完成。",
    "account.upload.zip_done": "📦 ZIP Session 导入完成",
    "account.upload.zip_success": "✅ 成功：{count}",
    "account.upload.zip_failed": "❌ 失败：{count}",
    "account.upload.zip_quota": "⏭ 因配额已满跳过：{count}",
    "account.upload.unknown_phone": "未知手机号",
    "account.upload.unnamed": "未命名.session",
    "account.upload.zip_invalid": "❌ ZIP 压缩包已损坏或格式无效",
    "account.upload.zip_empty": "❌ ZIP 中未找到 .session 文件",
    "account.upload.zip_too_many": "❌ ZIP 中最多允许 {count} 个 Session 文件",
    "account.upload.zip_encrypted": "❌ 加密的 Session 文件不受支持",
    "account.upload.zip_session_too_large": "❌ Session 文件解压后超过 40 KB",
    "account.upload.zip_extract_failed": "❌ Session 文件解压失败",
    "account.no_access": "无权限使用此功能",
    "account.session_releasing": "旧登录会话仍在释放中，请稍后重新添加账号",
    "account.qr_session_releasing": "旧扫码登录会话仍在释放中，请稍后重新添加账号",
    "account.qr.dependency_missing": "缺少二维码依赖，请先安装 requirements.txt 中的 qrcode[pil]",
    "plans.admin_current": "\n\n━━━━━━━━━━━━\n\n{badge} {plan} · 管理权限\n托管配额 · {quota}",
    "payment.fulfilled_standard": "╭─ ✦ 尊享权益\n│ 方案等级  ·  {plan}\n│ 托管席位  ·  {quota}\n│ 尊享周期  ·  {days} 天{discount}\n╰─ 权益已自动激活",
    "payment.fulfilled_upgrade": "╭─ ✦ 尊享权益\n│ 方案等级  ·  {plan}\n│ 托管席位  ·  {quota}\n│ 升级差价  ·  {amount} USDT\n│ 权益到期  ·  {expiry}\n╰─ 原到期时间保持不变",
    "payment.fulfilled_discount": "\n│ 周期礼遇  ·  实际节省 {percent}%",
    "payment.fulfilled_selection": "\n\n如果现有托管账户超过新配额，请进入 VIP 中心选择要恢复的账户。",
    "payment.plan.go": "GO · 轻享方案",
    "payment.plan.plus": "PLUS · 进阶方案",
    "payment.plan.pro": "PRO · 尊享方案",
    "payment.plan.custom": " · 专属席位",
    "payment.provider.upgrade": "{title}｜尊享权益升级{target}",
    "payment.provider.subscription": "{title}｜{days}天尊享订阅{seats}",
    "payment.provider.target_seats": "至{quota}席",
    "payment.provider.seats": "｜{quota}席",
    "payment.error.admin": "管理员已拥有无限托管权限，无需购买订阅",
    "payment.error.open_order": "已有未完成的订阅订单，请先支付或取消原订单",
    "payment.error.scheduled_conflict": "已有待生效降档，只能续购相同的待生效方案",
    "payment.error.invalid_plan": "订阅方案无效",
    "payment.error.invalid_quota": "订阅配额无效",
    "payment.error.invalid_period": "订阅周期无效",
    "payment.error.upgrade_unavailable": "当前订阅无法升级到所选方案",
    "payment.error.rate_limited": "支付请求过于频繁，请稍后重试",
    "payment.error.unavailable": "支付服务暂时不可用，请稍后重试",
    "payment.error.invalid_response": "支付服务返回了无效响应，请稍后重试",
    "payment.error.save_failed": "支付订单保存失败，请稍后重试",
    "payment.error.invalid_request": "支付请求参数无效",
    "payment.error.order_owner": "该订单不属于您",
    "payment.error.order_paid": "订单已支付，无法取消",
    "payment.error.order_active": "订单已支付并生效，无法取消",
    "payment.error.cancel_check": "取消前无法确认订单状态：{error}",
    "payment.error.cancel_save": "取消订单保存失败，请稍后重试",
    "payment.error.not_found": "订单不存在",
    "payment.error.legacy": "遗留订阅订单仅供查看",
    "payment.error.expired": "订单已过期",
    "payment.error.cancelled": "订单已取消",
    "payment.error.legacy_missing_id": "旧订单缺少 unique_id，只能由管理员处理",
    "payment.error.validation": "支付订单校验失败，请联系管理员",
    "payment.error.fulfillment": "支付已确认，但订阅发放失败，请联系管理员",
}


USER_RESULT_EN: Dict[str, str] = {
    "hosting.clean_result.success": "✅ Cleanup complete",
    "hosting.clean_result.partial": "⚠️ Cleanup partly complete",
    "hosting.clean_result.failed": "❌ Cleanup failed",
    "hosting.clean_result.text": "{status}\n\nAccount: {phone}\nAction: {action}\n\nChats removed: {chats}\nContacts removed: {contacts}{error_block}",
    "hosting.clean_result.errors": "\n\nIssues:\n{errors}",
    "hosting.clean_result.more_errors": "• {count} more; see logs",
    "hosting.quota_full": "❌ Hosted-account limit reached ({used}/{quota}).\n\nUpgrade, add Plus seats, or remove an account.",
    "hosting.no_access": "❌ No access",
    "hosting.clean_age": "⏳ Cleanup is available in {wait}.",
    "hosting.wait_seconds": "{seconds}s",
    "hosting.wait_hours": "{hours}h",
    "hosting.wait_minutes": "{minutes}m",
    "hosting.account_healthy": "✅ <code>{phone}</code> is already hosted and online.",
    "hosting.account_busy": "⚠️ <code>{phone}</code> is in use. Try again shortly.",
    "hosting.account_rechecked": "✅ <code>{phone}</code> is already hosted and online.",
    "hosting.account_existing_offline": "⚠️ <code>{phone}</code> is already hosted but offline.",
    "hosting.operation_invalid": "❌ Session invalid\n\nAccount: <code>{phone}</code>\nAdd the account again or upload a new <code>.session</code> file.",
    "hosting.operation_offline": "❌ Account offline\n\nAccount: <code>{phone}</code>\nReason: {reason}\n\nThe Session was kept. Retry or reload it later.",
    "hosting.session_too_new": "⏳ This Session is too new to remove other devices. Try later or use Telegram.",
    "hosting.rate_limited": "⏳ Telegram rate limit. Try again in {seconds}s.",
    "hosting.cooldown": "⏳ Try again in {seconds}s.",
    "hosting.code_started": "✅ Login-code mode on for 30 minutes.",
    "hosting.code_stopped": "✅ Login-code mode off.",
    "hosting.account_deleted": "🗑 {phone} removed",
    "hosting.sessions_kicked": "✅ Other sessions removed",
    "hosting.clean_timeout_result": "Cleanup stopped after {seconds}s",
    "hosting.password_reset_wait": "✅ Password reset requested\n\nRemoves at: {time}",
    "hosting.password_reset_retry": "⚠️ Try again at {time}",
    "hosting.password_reset_ok": "✅ Reset request processed\n\nCheck Two-Step Verification in Telegram.",
    "hosting.password_reset_sent": "✅ Reset request sent. Check Telegram.",
    "hosting.password_change_format": "❌ Send: old-password new-password",
    "hosting.password_changed": "✅ Password changed",
    "hosting.password_old_wrong": "❌ Wrong current password",
    "hosting.password_new_empty": "❌ Enter a new password",
    "hosting.password_set": "✅ Password set",
    "hosting.password_already_set": "❌ A password is already set. Choose Change password.",
    "hosting.password_old_empty": "❌ Enter the current password",
    "hosting.password_cleared": "✅ Password removed",
    "hosting.clean_error.dialogs": "Could not list chats",
    "hosting.clean_error.block_bot": "Could not block bot",
    "hosting.clean_error.delete_chat": "Could not remove chat",
    "hosting.clean_error.missing_contacts": "Could not remove {count} contacts with missing details",
    "hosting.clean_error.delete_contacts": "Could not remove contacts",
    "hosting.clean_error.invalid_type": "Invalid cleanup type",
    "notify.session_unavailable": "📡 Session invalid\n\nCheck: {source}\nAccount: {phone}\nStatus: Disconnected\n\nAdd the account again or upload a new .session file.",
    "notify.session_source.startup": "Startup",
    "notify.session_source.manual_reload": "Manual reload",
    "notify.session_source.connection": "Connection check",
    "device.already_expired": "🛡️ Device session already expired.",
    "transfer.error.invalid_phone": "❌ Invalid account number",
    "transfer.error.target_quota": "❌ Recipient account limit reached",
    "transfer.error.target_duplicate": "❌ Recipient already hosts this account",
    "transfer.error.target_session_exists": "❌ Recipient already has this Session",
    "transfer.error.source_session_missing": "❌ Session file not found",
    "transfer.error.journal_failed": "❌ Transfer could not start. Try again.",
    "transfer.error.metadata_failed": "❌ Transfer state could not be saved. Try again.",
    "transfer.error.rollback_failed": "❌ Recovery failed. Contact an administrator.",
    "transfer.error.source_busy": "❌ Session is in use. Try again shortly.",
    "transfer.error.move_failed": "❌ Transfer failed. The account was restored.",
    "transfer.error.target_load_failed": "❌ Recipient setup failed. The account was restored.",
    "transfer.notify_failed": "⚠️ Transfer complete, but the recipient was not notified.",
    "account.upload.zip_done": "📦 ZIP import complete",
    "account.upload.zip_success": "✅ Imported: {count}",
    "account.upload.zip_failed": "❌ Failed: {count}",
    "account.upload.zip_quota": "⏭ Skipped (limit reached): {count}",
    "account.upload.unknown_phone": "Unknown phone",
    "account.upload.unnamed": "unnamed.session",
    "account.upload.zip_invalid": "❌ Invalid or damaged ZIP file",
    "account.upload.zip_empty": "❌ No .session files found in the ZIP",
    "account.upload.zip_too_many": "❌ ZIP files can contain up to {count} Sessions",
    "account.upload.zip_encrypted": "❌ Encrypted Sessions are not supported",
    "account.upload.zip_session_too_large": "❌ Extracted Session exceeds 40 KB",
    "account.upload.zip_extract_failed": "❌ Could not extract the Session",
    "account.no_access": "No access",
    "account.session_releasing": "The previous login is closing. Try again shortly.",
    "account.qr_session_releasing": "The previous QR login is closing. Try again shortly.",
    "account.qr.dependency_missing": "QR support is not installed.",
    "plans.admin_current": "\n\n━━━━━━━━━━━━\n\n{badge} {plan} · Admin\nHosted seats: {quota}",
    "payment.fulfilled_standard": "Plan: {plan}\nSeats: {quota}\nPeriod: {days} days{discount}",
    "payment.fulfilled_upgrade": "Plan: {plan}\nSeats: {quota}\nUpgrade: {amount} USDT\nExpires: {expiry}",
    "payment.fulfilled_discount": "\nSaved: {percent}%",
    "payment.fulfilled_selection": "\n\nChoose which accounts to resume in VIP if you exceed the new limit.",
    "payment.plan.go": "GO",
    "payment.plan.plus": "PLUS",
    "payment.plan.pro": "PRO",
    "payment.plan.custom": " · Custom seats",
    "payment.provider.upgrade": "{title} | Upgrade{target}",
    "payment.provider.subscription": "{title} | {days} days{seats}",
    "payment.provider.target_seats": " to {quota} seats",
    "payment.provider.seats": " | {quota} seats",
    "payment.error.admin": "Admins already have unlimited seats.",
    "payment.error.open_order": "Pay or cancel the open order first.",
    "payment.error.scheduled_conflict": "Only the scheduled plan can be renewed.",
    "payment.error.invalid_plan": "Invalid plan",
    "payment.error.invalid_quota": "Invalid seat count",
    "payment.error.invalid_period": "Invalid billing period",
    "payment.error.upgrade_unavailable": "This upgrade is not available",
    "payment.error.rate_limited": "Too many payment requests. Try again later.",
    "payment.error.unavailable": "Payment service unavailable. Try again later.",
    "payment.error.invalid_response": "Invalid payment response. Try again later.",
    "payment.error.save_failed": "Could not save the order. Try again.",
    "payment.error.invalid_request": "Invalid payment request",
    "payment.error.order_owner": "This order belongs to another user.",
    "payment.error.order_paid": "This order is already paid.",
    "payment.error.order_active": "This order is already active.",
    "payment.error.cancel_check": "Could not verify the order: {error}",
    "payment.error.cancel_save": "Could not cancel the order. Try again.",
    "payment.error.not_found": "Order not found",
    "payment.error.legacy": "Legacy order; view only",
    "payment.error.expired": "Order expired",
    "payment.error.cancelled": "Order cancelled",
    "payment.error.legacy_missing_id": "Legacy order. Contact an administrator.",
    "payment.error.validation": "Order validation failed. Contact an administrator.",
    "payment.error.fulfillment": "Payment confirmed, but activation failed. Contact an administrator.",
    "about.long_description": (
        "🛡️ Account Protection & Hosting · Service Overview\n\n"
        "This project brings common Telegram account-management tools into one organized interface. Users can add accounts according to their needs, then review account counts, connection states, and available management actions from a central menu. The interface is designed to explain the purpose of each step and highlight important notices so routine account administration is easier to follow.\n\n"
        "The account setup flow may offer phone-number login, QR authorization, or Session-file import. The exact steps differ by method, so always follow the instructions currently displayed by the bot. Login codes, two-step verification passwords, and Session files are sensitive credentials. Never share them with strangers or enter them into untrusted devices or websites. Before using the service, make sure you are authorized to control the account and understand Telegram's own login and security rules.\n\n"
        "The account list provides a central view of accounts that have been added. Hosting tools group common management actions, such as checking account status, receiving login codes sent to an account, managing two-step verification, and cleaning chats or contacts when needed. Some actions may affect existing account data or other logged-in devices. Read every confirmation message carefully, and never run an irreversible action merely to test a feature.\n\n"
        "Protection settings let you manage the protection state of a selected account. Before enabling or pausing protection, verify that the selected account is correct and review the status shown by the bot. Reload can refresh account status. If a network interruption or temporary service issue occurs, wait and try again later instead of repeatedly submitting the same request.\n\n"
        "If an account meets the transfer requirements, the transfer feature can be used to hand it over to another eligible user. A transfer changes control of an account. Before proceeding, verify the recipient, account details, and all restrictions shown on screen. A completed transfer may not be reversible. Do not use this feature for accounts from unknown sources or accounts whose owner has not given permission.\n\n"
        "The VIP center displays subscription status, available capacity, plan details, and related benefits. The bot's current display is the source of truth for feature availability, account limits, subscription duration, and payment status. If an order appears incorrect or a payment result is delayed, keep the order number and relevant information, then contact an administrator through the official support entry. Never disclose login codes, two-step passwords, or the contents of a full Session file.\n\n"
        "Our aim is to make each feature easier to understand through a concise menu, clear prompts, and centralized status information. Verify the target account before every action, take extra care with deletion, logout, cleanup, transfer, and security settings, and review account sessions regularly. No automated tool can replace your own judgment when protecting an account.\n\n"
        "This project is developed and open-sourced by Xiao Ci (@APL313). You are welcome to study, use, and modify it in accordance with applicable laws, Telegram's terms of service, and the project's license. By using the project, you acknowledge that account-management actions may have consequences and that you are responsible for your own account and data operations."
    ),
}


ZH.update(ADMIN_ZH)
ZH.update(USER_RESULT_ZH)
EN.update(ADMIN_EN)
EN.update(USER_RESULT_EN)


CATALOGS = {"zh": ZH, "en": EN}


def normalize_language(language_code: object) -> str:
    """Map Telegram language codes to one of the supported languages."""
    if language_code is None:
        return DEFAULT_LANGUAGE
    value = str(language_code).strip().lower().replace("_", "-")
    if not value:
        return DEFAULT_LANGUAGE
    return "zh" if value == "zh" or value.startswith("zh-") else "en"


def _fields(template: str) -> set[str]:
    return {
        field_name.split(".", 1)[0].split("[", 1)[0]
        for _, field_name, _, _ in Formatter().parse(template)
        if field_name
    }


def validate_catalogs() -> None:
    expected = set(ZH)
    if set(EN) != expected:
        missing = sorted(expected - set(EN))
        extra = sorted(set(EN) - expected)
        raise RuntimeError(f"locale key mismatch: missing={missing}, extra={extra}")
    for key in expected:
        if _fields(ZH[key]) != _fields(EN[key]):
            raise RuntimeError(f"locale placeholder mismatch: {key}")


class RichText(str):
    """HTML text produced by :func:`t`; never escaped again when nested."""


_ANY_TAG_RE = re.compile(r"</?(?:b|i|u|s|code|pre|a|blockquote)\b[^>]*>")


def strip_rich(text):
    """Plain-text form of rich text, for places Telegram never parses
    (callback alerts, button labels, inline result titles)."""
    if not isinstance(text, str) or "<" not in text and "&" not in text:
        return text
    from html import unescape
    return unescape(_ANY_TAG_RE.sub("", text))


_ID_FIELDS = (
    "phone", "display_phone", "user_id", "target_user_id", "id", "order_id",
    "unique_id", "to_user_id", "from_user_id", "audit_id",
)
_LEAD_STOPS = "：:。，,！!？?"
_SKIP_PREFIXES = ("about.", "language.name")


def _bold_lead(line: str) -> str:
    """Bold a line's lead clause (up to the first colon or sentence stop)."""
    if not line.strip() or "<" in line:
        return line
    depth = 0
    cut = None
    for index, char in enumerate(line):
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(0, depth - 1)
        elif depth == 0 and char in _LEAD_STOPS:
            cut = index
            break
    if cut is not None and char in "：:":
        head, tail = line[:cut + 1], line[cut + 1:]
    elif cut is not None:
        head, tail = line[:cut], line[cut:]
    else:
        head, tail = line, ""
    # keep leading emoji / bullets outside of nothing: bold the whole head
    if not head.strip() or len(head) > 60:
        return line
    return f"<b>{head}</b>{tail}"


def _enrich_template(template: str) -> str:
    """Give a plain message template consistent rich-text structure."""
    if _ANY_TAG_RE.search(template):
        return template
    if len(template) <= 12 and "\n" not in template and "{" not in template:
        return template  # short label / button text
    if len([line for line in template.split("\n") if line.strip()]) <= 1:
        # Single-line texts are often fragments (durations, status words)
        # that other messages embed, so they stay plain.
        return template
    text = template
    for name in _ID_FIELDS:
        text = text.replace("{" + name + "}", "<code>{" + name + "}</code>")
    text = text.replace("{error}", "<code>{error}</code>")
    lines = text.split("\n")
    nonblank = [i for i, line in enumerate(lines) if line.strip()]
    if len(nonblank) <= 1:
        return "\n".join(_bold_lead(line) for line in lines)
    title = lines[nonblank[0]]
    if "<" not in title.replace("<code>", "").replace("</code>", ""):
        # Leading emoji stays outside the tag: callers branch on the first
        # character of a result (for example "✅" means success).
        lead = re.match(r"^[^\w<{]*", title).group(0)
        lines[nonblank[0]] = f"{lead}<b>{title[len(lead):]}</b>" if title[len(lead):] else title
    for i in nonblank[1:]:
        line = lines[i]
        if line.lstrip().startswith(("①", "②", "③", "④", "⑤", "⑥", "⑦", "⑧", "⑨")):
            lines[i] = f"<b>{line}</b>"
            continue
        if line.lstrip().startswith(("•", "├", "└", "{", "-")):
            continue
        for stop in ("：", ": "):
            if stop in line and line.index(stop) <= 24 and "{" not in line[:line.index(stop)]:
                at = line.index(stop) + (1 if stop == "：" else 1)
                label, rest = line[:at], line[at:]
                if "<" not in label:
                    lines[i] = f"<b>{label}</b>{rest}"
                break
    return "\n".join(lines)


def _enrich_catalog(catalog: Dict[str, str]) -> None:
    for key, template in list(catalog.items()):
        if key.startswith(_SKIP_PREFIXES):
            continue
        catalog[key] = _enrich_template(template)


_RICH_TAG_RE = re.compile(r"</?(?:b|i|u|s|code|pre|a|blockquote)\b[^>]*>")


def t(language: str, key: str, **values: object) -> str:
    language = language if language in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    try:
        template = CATALOGS[language][key]
    except KeyError as error:
        raise KeyError(f"unknown localization key: {key}") from error
    if _RICH_TAG_RE.search(template):
        # Rich-text (HTML) template: escape dynamic text so names, phone
        # numbers and error details can never break the markup. Text that is
        # already rich (another t() result) is inserted as-is.
        values = {
            key: (
                _html_escape(value, quote=False)
                if isinstance(value, str) and not isinstance(value, RichText)
                else value
            )
            for key, value in values.items()
        }
        return RichText(template.format(**values))
    return template.format(**values)


_PAYMENT_ERROR_RULES = (
    (r"订单不存在", "payment.error.not_found"),
    (r"遗留订阅订单", "payment.error.legacy"),
    (r"订单已过期", "payment.error.expired"),
    (r"订单已取消", "payment.error.cancelled"),
    (r"旧订单缺少unique_id", "payment.error.legacy_missing_id"),
    (r"支付订单.*校验|金额不一致", "payment.error.validation"),
    (r"支付已确认.*发放失败", "payment.error.fulfillment"),
    (r"未知订阅套餐|套餐不支持|不支持自定义配额", "payment.error.invalid_plan"),
    (r"配额不能|扩容至少|自定义配额", "payment.error.invalid_quota"),
    (r"订阅周期|计费周期", "payment.error.invalid_period"),
    (r"可抵扣|待生效方案|升级方案|剩余期限|目标方案价格|升级差价", "payment.error.upgrade_unavailable"),
    (r"频繁|HTTP 429", "payment.error.rate_limited"),
    (r"超时|网络|暂时不可用|请求失败|系统异常", "payment.error.unavailable"),
    (r"非JSON|格式错误|数据不完整|商户不匹配|验签失败", "payment.error.invalid_response"),
    (r"保存失败|订单保存", "payment.error.save_failed"),
    (r"金额|必填参数", "payment.error.invalid_request"),
)


def localized_payment_error(language: str, value: object) -> str:
    """Translate known subscription and payment errors without a generic UI fallback."""
    text_value = str(value or "")
    if language != "en" or not re.search(r"[\u4e00-\u9fff]", text_value):
        return text_value
    for pattern, key in _PAYMENT_ERROR_RULES:
        if re.search(pattern, text_value):
            return t(language, key)
    return t(language, "payment.error.unavailable")


_LEGACY_EN_RULES = (
    (r"验证码已发送", "📱 Login code sent. Send the code."),
    (r"二维码已过期|验证码已过期", "❌ Code expired. Start again."),
    (r"验证码.*无效|验证码.*错误", "❌ Invalid code. Try again."),
    (r"二级密码.*错误|旧二级密码错误", "❌ Incorrect two-step password."),
    (r"二级密码", "🔐 Send the two-step password."),
    (r"操作过于频繁|请求过于频繁", "⏳ Too many requests. Try again later."),
    (r"账户不存在|未找到.*账户|不在.*名下", "❌ Account not found."),
    (r"没有.*权限|无权限|只有VIP", "❌ No access."),
    (r"托管.*离线|连接.*中断|客户端当前不可用", "❌ Account is offline."),
    (r"已登录|登录成功", "✅ Login complete."),
    (r"转让成功", "✅ Transfer complete."),
    (r"创建成功|上传成功|清理完成|已开启|已恢复|已停止|已退出|处理完成", "✅ Done."),
    (r"已暂停", "⏸ Paused."),
    (r"失败|错误|无效|不可用|无法", "❌ Operation failed."),
)


def localized_result(language: str, value: object) -> str:
    """Localize legacy service results until all services return stable codes."""
    text_value = str(value or "")
    if language != "en" or not re.search(r"[\u4e00-\u9fff]", text_value):
        return text_value
    for pattern, replacement in _LEGACY_EN_RULES:
        if re.search(pattern, text_value):
            return replacement
    return "The operation finished."


_enrich_catalog(ZH)
_enrich_catalog(EN)
validate_catalogs()
