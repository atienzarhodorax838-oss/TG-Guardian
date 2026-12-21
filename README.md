# Anti-Login

**Anti-Login** — Telegram account protection and management bot built with Python and Telethon.

[![Tests](https://github.com/<OWNER>/<REPOSITORY>/actions/workflows/tests.yml/badge.svg)](https://github.com/<OWNER>/<REPOSITORY>/actions/workflows/tests.yml)

> Replace `<OWNER>/<REPOSITORY>` in the badge URL after creating your GitHub repository.

## Project overview

Anti-Login provides a Telegram-based interface for managing connected accounts and related security workflows. The repository includes account/session management, login-code monitoring, new-device authorization handling, login-unlock reminders, account transfer and hosting workflows, localization, and administrative controls.

The exact features available at runtime depend on the operator's Telegram configuration and enabled payment/hosting settings. Review the source and configure the bot before deployment.

## Main capabilities

- Account and session lifecycle management.
- Login-code monitoring and rate limiting.
- New-device authorization review.
- Anti-login controls for connected accounts.
- Login-unlock reminders with timezone support.
- Account transfer and hosting workflows.
- Chinese and English localization.
- Administrative tools, audit records, and automated tests.

## Requirements

- Python 3.12 or newer.
- A Telegram bot token.
- Telegram API credentials (`API_ID` and `API_HASH`).
- Additional payment credentials only if payment-related features are enabled.

## Quick start

1. Clone the repository:

   ```bash
   git clone https://github.com/<OWNER>/<REPOSITORY>.git
   cd <REPOSITORY>
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Linux/macOS
   source .venv/bin/activate
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

4. Create your private configuration file:

   ```bash
   # Linux/macOS
   cp config.example.py config.py
   # Windows PowerShell
   Copy-Item config.example.py config.py
   ```

5. Edit `config.py` and enter your own credentials and administrator IDs. Never commit `config.py`, bot tokens, session files, or runtime data.

6. Start the bot:

   ```bash
   python bot_main.py
   ```

## Configuration and secret handling

`config.example.py` is a template. `config.py` is intentionally excluded from version control by `.gitignore`.

Keep all of the following private:

- Telegram bot tokens and API credentials.
- Telegram session files.
- User data and account metadata.
- Payment credentials and provider secrets.
- Logs or backups that may contain account identifiers.

If a real credential was ever committed or shared, revoke or rotate it with the relevant provider. Removing it from the latest commit does not remove it from Git history.

## Tests

Install development dependencies and run:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The GitHub Actions workflow runs the test suite on Linux and Windows.

## Release integrity (SHA-256)

For a release archive, generate a SHA-256 checksum sidecar:

```bash
python scripts/sha256_manifest.py Anti-Login-v1.0.0.zip
```

This creates `Anti-Login-v1.0.0.zip.sha256`. Verify it after downloading:

```bash
python scripts/sha256_manifest.py --verify Anti-Login-v1.0.0.zip
```

SHA-256 detects accidental changes and helps verify that a downloaded file matches the published checksum. It does **not** encrypt files, hide credentials, or prove who published an artifact. Publish the checksum alongside the release archive over the same trusted release channel.

## Project attribution

This is an open-source project. The author does not charge any fees. Do not impersonate the author or misrepresent this project for paid resale. Official open-source release: https://t.me/APL313/2998. Author: 小辞 (@APL313); https://t.me/APL313; https://t.me/APL520.

## Official project links

- Official source announcement: https://t.me/APL313/2998
- Author channel: https://t.me/APL313
- Author homepage: https://t.me/APL520

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

The MIT License permits commercial use and redistribution when its conditions are met. Project attribution and anti-impersonation statements do not override the rights granted by the MIT License.

## Disclaimer

Use this software only with accounts and systems you are authorized to manage. You are responsible for protecting credentials, complying with Telegram's terms, and following applicable laws. The software is provided "as is", without warranty.
