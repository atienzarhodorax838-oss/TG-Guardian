# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class SessionCleanupResult:
    ok: bool
    action: str
    reason: str
    path: str = ""


@dataclass
class ExistingAccountCheck:
    action: str
    phone: str
    message: str
    status: str = ""
    reason: str = ""


@dataclass
class AccountTransferResult:
    ok: bool
    code: str
    message: str
    phone: str = ""
    from_user_id: int = 0
    to_user_id: int = 0
    target_notified: bool = False
    message_key: str = ""
    message_values: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AccountCleanupResult:
    status: str
    chats_deleted: int = 0
    contacts_deleted: int = 0
    errors: List[str] = field(default_factory=list)
