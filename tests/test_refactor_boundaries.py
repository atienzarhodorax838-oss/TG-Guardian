# 项目由小辞t.me/APL520与Claude共同开发支持二改



import asyncio
import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from accounts import account_runtime
from accounts.account_runtime import AccountRuntime
from accounts.login_code_monitor import extract_sign_in_codes
from handlers.handler_utils import clear_state, get_state, require_access, set_state
from storage import data_manager
from storage.data_manager import (
    DataManager,
    USER_DATA_SCHEMA_VERSION,
)


class LoginCodeTests(unittest.TestCase):
    def test_extracts_plain_and_hyphenated_codes(self):
        self.assertEqual(extract_sign_in_codes("Code 12345 or 1-2-3-4-5-6"), ["12345", "123456"])

    def test_ignores_parenthesized_identifier_and_wrong_lengths(self):
        self.assertEqual(extract_sign_in_codes("id (12345), 1234, 12345678"), [])


class RuntimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_close_cancels_tasks_and_clears_registries(self):
        runtime = AccountRuntime()
        task = asyncio.create_task(asyncio.Event().wait())
        runtime.register_task(runtime.client_tasks, "account", task)
        await runtime.close()
        self.assertTrue(task.cancelled())
        self.assertEqual(runtime.client_tasks, {})

    async def test_registering_replacement_cancels_previous_task(self):
        runtime = AccountRuntime()
        first = asyncio.create_task(asyncio.Event().wait())
        second = asyncio.create_task(asyncio.Event().wait())
        runtime.register_task(runtime.client_tasks, "account", first)
        runtime.register_task(runtime.client_tasks, "account", second)
        await asyncio.sleep(0)
        self.assertTrue(first.cancelled())
        await runtime.close()

    async def test_access_is_blocked_until_hosted_sessions_finish_loading(self):
        event = SimpleNamespace(sender_id=7, respond=AsyncMock())
        account_runtime.mark_not_ready()
        with patch.object(DataManager, "get_user_language", return_value="zh"):
            self.assertFalse(await require_access(event))
        event.respond.assert_awaited_once()


class StateStoreTests(unittest.TestCase):
    def test_state_helpers_round_trip(self):
        set_state(7, flow="wait_login_code", phone="+12345", token="x")
        self.assertEqual(
            get_state(7),
            {"flow": "wait_login_code", "phone": "+12345", "token": "x"},
        )
        clear_state(7, "token")
        self.assertNotIn("token", get_state(7))
        clear_state(7)
        self.assertEqual(get_state(7), {})


class CurrentSchemaTests(unittest.TestCase):

    def test_legacy_schema_is_rejected_without_startup_backup(self):
        old_data = data_manager.user_data
        old_loaded = data_manager.data_load_succeeded
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = os.path.join(directory, "users.json")
                with open(path, "w", encoding="utf-8") as stream:
                    json.dump({"42": {"is_vip": True}}, stream)
                with patch.object(data_manager, "DATA_FILE", path):
                    self.assertFalse(DataManager.load_user_data())
                self.assertEqual(
                    [name for name in os.listdir(directory) if name.endswith(".backup")],
                    [],
                )
        finally:
            data_manager.user_data = old_data
            data_manager.data_load_succeeded = old_loaded
            DataManager.rebuild_subscription_index()


if __name__ == "__main__":
    unittest.main()
