<!-- 项目由小辞t.me/APL520与Claude共同开发支持二改 -->
# Security Policy

## Reporting a vulnerability

Do not disclose credentials, Telegram Session files, payment secrets, private
keys, or personal data in a public issue.

Contact the maintainer privately through the channel listed by 小辞
(`@APL313`) and include only the minimum information needed to reproduce the
problem. Use sanitized logs and synthetic accounts. If a credential may have
been exposed, revoke it before sending any report.

Security reports should include the affected release, impact, reproduction
steps, and a proposed mitigation when available. Do not attach production
Session databases, configuration files, backups, payment payloads, or user
records.

## Supported version

Security fixes target the latest published release. Operators should verify
Release SHA-256 checksums, keep the service account unprivileged, protect
`/etc/anti-login/config.py`, and restrict `/var/lib/anti-login` and its backups.

Copyright (c) 2026 小辞 (`@APL313`). Licensed under MIT.
