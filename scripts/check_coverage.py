# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




from __future__ import annotations

import subprocess
import sys


PRODUCTION_TARGETS = (
    "accounts",
    "handlers",
    "payments",
    "reminders",
    "storage",
    "bot_main",
    "localization",
    "migrate_runtime_data",
    "settings",
)

CORE_GROUPS = {
    "payments": "payments/*",
    "storage": "storage/*",
    "account support": ",".join(
        (
            "accounts/account_runtime.py",
            "accounts/account_session_files.py",
            "accounts/login_code_monitor.py",
            "accounts/session_upload.py",
        )
    ),
}


def run(command: list[str]) -> None:
    completed = subprocess.run(command, check=False)
    if completed.returncode:
        raise SystemExit(completed.returncode)


def main() -> None:
    coverage_args = [item for target in PRODUCTION_TARGETS for item in ("--cov", target)]
    run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            *coverage_args,
            "--cov-branch",
            "--cov-report=term-missing",
            "--cov-report=xml:.pytest_cache/coverage.xml",
            "--cov-report=json:.pytest_cache/coverage.json",
            "--cov-fail-under=84",
        ]
    )
    for name, include in CORE_GROUPS.items():
        print(f"Checking {name} coverage >= 90%")
        run(
            [
                sys.executable,
                "-m",
                "coverage",
                "report",
                f"--include={include}",
                "--fail-under=90",
            ]
        )


if __name__ == "__main__":
    main()
