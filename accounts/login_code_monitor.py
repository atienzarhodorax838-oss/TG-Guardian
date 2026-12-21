# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




import re
from typing import List


def extract_sign_in_codes(text: str) -> List[str]:
    """Extract 5-7 digit Telegram codes with optional interleaved hyphens."""
    if not text:
        return []
    codes = []
    for match in re.finditer(r"(?<![0-9])[0-9][0-9-]*(?![0-9])", text):
        candidate = match.group(0)
        before = text[:match.start()].rstrip()
        after = text[match.end():].lstrip()
        if before.endswith("(") and after.startswith(")"):
            continue
        code = candidate.replace("-", "")
        if 5 <= len(code) <= 7:
            codes.append(code)
    return codes
