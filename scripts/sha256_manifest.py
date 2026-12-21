"""Create or verify a SHA-256 sidecar for a file or directory."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sidecar_path(path: Path) -> Path:
    return path.with_name(path.name + ".sha256")


def create_checksum(path: Path) -> Path:
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"not a file: {path}")
    output = sidecar_path(path)
    output.write_text(f"{sha256_file(path)}  {path.name}\n", encoding="ascii")
    return output


def verify_checksum(path: Path) -> bool:
    path = path.resolve()
    sidecar = sidecar_path(path)
    if not sidecar.is_file():
        raise FileNotFoundError(f"checksum file not found: {sidecar}")
    expected = sidecar.read_text(encoding="ascii").split()[0].lower()
    actual = sha256_file(path)
    if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise ValueError("invalid SHA-256 checksum format")
    return expected == actual


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="release file to checksum")
    parser.add_argument("--verify", action="store_true", help="verify an existing .sha256 file")
    args = parser.parse_args()
    if args.verify:
        valid = verify_checksum(args.path)
        print("OK: SHA-256 matches" if valid else "ERROR: SHA-256 mismatch")
        return 0 if valid else 1
    print(create_checksum(args.path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
