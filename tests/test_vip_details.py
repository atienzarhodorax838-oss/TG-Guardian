# 作者：小辞
# 官方开源发布地址：https://t.me/APL313/2998
# 作者主页/项目发布与联系：
# https://t.me/APL313
# https://t.me/APL520
# 项目性质：开源项目，任何人均可免费获取、学习和使用；作者不收取任何费用。
# 版权声明：禁止未经授权倒卖、收费转售或冒用原作者名义收费；如发现此类行为，原作者将依法追究相关责任。




import unittest

from storage import data_manager
from storage.data_manager import DataManager


class VipDetailsTests(unittest.TestCase):
    def setUp(self):
        self.original_user_data = data_manager.user_data
        data_manager.user_data = {}

    def tearDown(self):
        data_manager.user_data = self.original_user_data

    def test_get_subscription_uses_current_structure(self):
        data_manager.user_data[123] = {
            "subscription": {
                "plan_id": "pro",
                "quota": None,
                "expires_at": "2999-08-15T23:59:58.123456",
            },
        }

        subscription = DataManager.get_subscription(123)

        self.assertEqual(subscription["expires_at"], "2999-08-15T23:59:58.123456")

    def test_get_subscription_handles_missing_or_invalid_data(self):
        data_manager.user_data[123] = {
            "subscription": {"plan_id": "pro", "expires_at": "invalid"}
        }

        self.assertIsNone(DataManager.get_subscription(123))
        self.assertIsNone(DataManager.get_subscription(456))
