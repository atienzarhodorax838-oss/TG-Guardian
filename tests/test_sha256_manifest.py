from pathlib import Path

from scripts.sha256_manifest import create_checksum, sha256_file, verify_checksum


def test_checksum_create_and_verify(tmp_path: Path):
    artifact = tmp_path / "release.zip"
    artifact.write_bytes(b"release artifact")
    sidecar = create_checksum(artifact)
    assert sidecar.read_text(encoding="ascii").startswith(sha256_file(artifact))
    assert verify_checksum(artifact)


def test_checksum_detects_tampering(tmp_path: Path):
    artifact = tmp_path / "release.zip"
    artifact.write_bytes(b"original")
    create_checksum(artifact)
    artifact.write_bytes(b"modified")
    assert not verify_checksum(artifact)
