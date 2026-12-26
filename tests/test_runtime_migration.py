# 项目由小辞t.me/APL520与Claude共同开发支持二改



import json
from pathlib import Path

from migrate_runtime_data import (
    apply_migration,
    build_migration,
)


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")




def test_metadata_recovery_state_is_never_pruned(tmp_path):
    user_path = tmp_path / "user_data.json"
    order_path = tmp_path / "orders.json"
    metadata_path = tmp_path / "metadata.json"
    sessions_dir = tmp_path / "sessions"
    _write(user_path, {"schema_version": 1})
    _write(order_path, {"schema_version": 1, "orders": {}})
    _write(
        metadata_path,
        {
            "version": 5,
            "accounts": {
                "1:1": {"pending_authorizations": {"x": {}}},
                "2:2": {"last_transferred_at": 123},
                "3:3": {},
            },
        },
    )
    outputs, report = build_migration(
        user_path, order_path, metadata_path, sessions_dir
    )
    assert report["metadata_removed"] == 1
    assert outputs[metadata_path]["version"] == 6
    assert set(outputs[metadata_path]["accounts"]) == {"1:1", "2:2"}
