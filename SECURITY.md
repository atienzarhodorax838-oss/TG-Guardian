# Security Policy

## Reporting a vulnerability

Do not publish credentials, session files, account identifiers, or a working exploit in a public issue.

For sensitive reports, contact the project maintainer through the official channel:
https://t.me/APL313

Include the affected version, impact, reproduction steps, and any relevant logs after removing secrets and personal data.

## Deployment guidance

- Use a dedicated bot account and restrict administrator IDs.
- Store credentials outside source control.
- Protect session files and runtime storage with restrictive filesystem permissions.
- Rotate credentials immediately if they may have been exposed.
- Keep dependencies updated and review changes before deploying.
