# 项目由小辞t.me/APL520与Claude共同开发支持二改
"""公益版：不限托管数量，订阅同步只需确保已托管账号全部恢复运行。"""
import copy
import unittest
from unittest.mock import AsyncMock, patch

import bot_main
from accounts.account_manager import AccountManager
from storage import data_manager
from storage.data_manager import DataManager


class SubscriptionCoordinationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.original = copy.deepcopy(data_manager.user_data)
        data_manager.user_data.clear()
        data_manager.user_data.update(DataManager._default_data())
        data_manager.subscription_expiry_index.clear()

    def tearDown(self):
        data_manager.user_data.clear()
        data_manager.user_data.update(self.original)
        DataManager.rebuild_subscription_index()

    async def test_reconcile_resumes_all_hosted_accounts_without_suspending(self):
        suspend = AsyncMock(return_value=0)
        resume = AsyncMock(return_value=3)
        with patch.object(AccountManager, "suspend_user_accounts", suspend), patch.object(
            AccountManager, "resume_selected_accounts", resume
        ):
            resumed = await bot_main._reconcile_user_subscription(21)

        self.assertEqual(resumed, 3)
        resume.assert_awaited_once_with(21)
        suspend.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
