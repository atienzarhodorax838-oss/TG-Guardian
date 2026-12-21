# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




import os


def session_related_paths(session_path: str):
    if not session_path:
        return []
    return [
        session_path,
        session_path + "-journal",
        session_path + "-shm",
        session_path + "-wal",
    ]


def safe_remove_session_files(session_path: str):
    for p in session_related_paths(session_path):
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass
