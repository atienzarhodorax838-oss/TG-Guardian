# 项目由小辞t.me/APL520与Claude共同开发支持二改



import copy
import os
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

from accounts.account_manager import AccountManager
from storage import data_manager
from storage.data_manager import DataManager


class SubscriptionTests(unittest.TestCase):
    def setUp(self):
        self.original = copy.deepcopy(data_manager.user_data)
        data_manager.user_data.clear()
        data_manager.user_data.update(DataManager._default_data())
        data_manager.subscription_expiry_index.clear()

    def tearDown(self):
        data_manager.user_data.clear()
        data_manager.user_data.update(self.original)
        DataManager.rebuild_subscription_index()


    def test_subscription_badges_progress_without_using_admin_crown(self):
        self.assertEqual(DataManager.get_subscription_badge('go'), '🥉')
        self.assertEqual(DataManager.get_subscription_badge('plus'), '🥈')
        self.assertEqual(DataManager.get_subscription_badge('pro'), '🥇')
        self.assertEqual(DataManager.get_subscription_badge('admin'), '👑')
        self.assertEqual(DataManager.get_subscription_badge('unknown'), '✦')

    def test_get_subscription_is_pure_read(self):
        expiry = datetime.now() - timedelta(seconds=1)
        scheduled_expiry = datetime.now() + timedelta(days=12)
        data_manager.user_data[7] = {
            'subscription': {
                'plan_id': 'plus',
                'quota': 10,
                'starts_at': (expiry - timedelta(days=30)).isoformat(),
                'expires_at': expiry.isoformat(),
                'scheduled': {
                    'plan_id': 'pro',
                    'quota': None,
                    'starts_at': expiry.isoformat(),
                    'expires_at': scheduled_expiry.isoformat(),
                },
            },
        }
        before = copy.deepcopy(data_manager.user_data[7])
        subscription = DataManager.get_subscription(7, include_inactive=True)
        self.assertEqual(subscription['plan_id'], 'plus')
        self.assertEqual(data_manager.user_data[7], before)



    def test_renew_upgrade_and_scheduled_downgrade(self):
        self.assertTrue(DataManager.apply_subscription(8, 'go', 2))
        first_expiry = datetime.fromisoformat(data_manager.user_data[8]['subscription']['expires_at'])
        self.assertTrue(DataManager.apply_subscription(8, 'plus', 15))
        upgraded = data_manager.user_data[8]['subscription']
        self.assertEqual(upgraded['plan_id'], 'plus')
        self.assertAlmostEqual(
            (datetime.fromisoformat(upgraded['expires_at']) - first_expiry).total_seconds(),
            timedelta(days=30).total_seconds(), delta=1,
        )
        # 公益版：降档立即生效，不再使用待生效计划
        self.assertTrue(DataManager.apply_subscription(8, 'go', 2))
        downgraded = data_manager.user_data[8]['subscription']
        self.assertEqual(downgraded['plan_id'], 'go')
        self.assertNotIn('scheduled', downgraded)
        self.assertTrue(downgraded['selection_required'])


    def test_expired_downgrade_clears_selection_and_requires_confirmation(self):
        expired = datetime.now() - timedelta(minutes=1)
        data_manager.user_data[12] = {
            'subscription': {
                'plan_id': 'plus', 'quota': 15,
                'starts_at': (expired - timedelta(days=30)).isoformat(),
                'expires_at': expired.isoformat(),
                'selected_accounts': [str(number) for number in range(100, 115)],
                'selection_required': False,
            },
        }

        self.assertTrue(DataManager.apply_subscription(
            12, 'go', 2, 
        ))
        subscription = data_manager.user_data[12]['subscription']
        self.assertEqual(subscription['selected_accounts'], [])
        self.assertTrue(subscription['selection_required'])

    def test_expired_pro_to_finite_plan_requires_confirmation(self):
        expired = datetime.now() - timedelta(minutes=1)
        data_manager.user_data[13] = {
            'subscription': {
                'plan_id': 'pro', 'quota': None,
                'starts_at': (expired - timedelta(days=30)).isoformat(),
                'expires_at': expired.isoformat(),
                'selected_accounts': ['111', '222'],
            },
        }

        self.assertTrue(DataManager.apply_subscription(
            13, 'go', 2, 
        ))
        subscription = data_manager.user_data[13]['subscription']
        self.assertEqual(subscription['selected_accounts'], [])
        self.assertTrue(subscription['selection_required'])

    def test_expired_same_plan_preserves_selection(self):
        expired = datetime.now() - timedelta(minutes=1)
        data_manager.user_data[14] = {
            'subscription': {
                'plan_id': 'go', 'quota': 2,
                'starts_at': (expired - timedelta(days=30)).isoformat(),
                'expires_at': expired.isoformat(),
                'selected_accounts': ['111'],
                'selection_required': False,
            },
        }

        self.assertTrue(DataManager.apply_subscription(
            14, 'go', 2, 
        ))
        subscription = data_manager.user_data[14]['subscription']
        self.assertEqual(subscription['selected_accounts'], ['111'])
        self.assertFalse(subscription['selection_required'])


    def test_selection_is_staged_until_finalized(self):
        DataManager.apply_subscription(16, 'go', 2)
        with patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertTrue(DataManager.set_selected_accounts(
                16, ['+111'], finalize=False
            ))
            self.assertTrue(data_manager.user_data[16]['subscription']['selection_required'])
            self.assertEqual(
                data_manager.user_data[16]['subscription']['selected_accounts'], ['111']
            )
            self.assertTrue(DataManager.set_selected_accounts(16, ['111'], finalize=True))
        self.assertFalse(data_manager.user_data[16]['subscription']['selection_required'])

    def test_quota_counts_retained_session_files(self):
        DataManager.apply_subscription(10, 'go', 2)
        with tempfile.TemporaryDirectory() as directory, patch(
            'accounts.account_manager.SESSIONS_DIR', directory
        ):
            open(os.path.join(directory, '10_111.session'), 'wb').close()
            open(os.path.join(directory, '10_222.session'), 'wb').close()
            # 公益版不限托管数量
            self.assertFalse(AccountManager.get_quota_status(10)['full'])
            self.assertTrue(AccountManager.can_add_hosted_account(10, '+333'))


class AccountSelectionRuntimeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.original = copy.deepcopy(data_manager.user_data)
        data_manager.user_data.clear()
        data_manager.user_data.update(DataManager._default_data())
        data_manager.subscription_expiry_index.clear()

    def tearDown(self):
        data_manager.user_data.clear()
        data_manager.user_data.update(self.original)
        DataManager.rebuild_subscription_index()

    async def test_pending_selection_cannot_resume_draft_accounts(self):
        DataManager.apply_subscription(17, 'go', 2)
        subscription = data_manager.user_data[17]['subscription']
        subscription.update({
            'selected_accounts': ['111'],
            'selection_required': True,
        })
        with patch.object(
            AccountManager, 'hosted_account_phones', return_value={'111'}
        ), patch.object(
            AccountManager, 'create_client_from_session', new=AsyncMock()
        ) as create_client:
            self.assertEqual(await AccountManager.resume_selected_accounts(17), 0)
        create_client.assert_not_awaited()

    def test_new_hosted_account_is_added_to_finite_subscription_selection(self):
        DataManager.apply_subscription(20, 'go', 2)
        with patch.object(
            AccountManager, 'hosted_account_phones', return_value={'111'}
        ), patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertTrue(AccountManager.ensure_account_selected(20, '+111'))

        subscription = data_manager.user_data[20]['subscription']
        self.assertEqual(subscription['selected_accounts'], [])
        self.assertFalse(subscription['selection_required'])

    async def test_confirmed_empty_selection_resumes_nothing(self):
        DataManager.apply_subscription(18, 'go', 2)
        subscription = data_manager.user_data[18]['subscription']
        subscription.update({
            'selected_accounts': [],
            'selection_required': False,
        })
        with patch.object(
            AccountManager, 'hosted_account_phones', return_value={'111', '222'}
        ), patch.object(
            AccountManager, 'create_client_from_session', new=AsyncMock()
        ) as create_client:
            self.assertEqual(await AccountManager.resume_selected_accounts(18), 0)
        create_client.assert_not_awaited()

    async def test_resume_starts_all_hosted_accounts_in_public_edition(self):
        DataManager.apply_subscription(19, 'go', 2)
        subscription = data_manager.user_data[19]['subscription']
        subscription.update({
            'selected_accounts': ['111', '222', '333'],
            'selection_required': False,
        })
        create_client = AsyncMock(return_value=(None, '+111', True, None))
        with patch.object(
            AccountManager, 'hosted_account_phones', return_value={'111', '222', '333'}
        ), patch('accounts.account_manager.os.path.exists', return_value=True), patch.object(
            AccountManager, 'create_client_from_session', create_client
        ):
            self.assertEqual(await AccountManager.resume_selected_accounts(19), 3)
        self.assertEqual(create_client.await_count, 3)


class SubscriptionAdminMutationTests(unittest.TestCase):
    def setUp(self):
        self.original = copy.deepcopy(data_manager.user_data)
        data_manager.user_data.clear()
        data_manager.user_data.update(DataManager._default_data())
        data_manager.subscription_expiry_index.clear()

    def tearDown(self):
        data_manager.user_data.clear()
        data_manager.user_data.update(self.original)
        DataManager.rebuild_subscription_index()

    def test_admin_grant_uses_exact_custom_days(self):
        before = datetime.now()
        with patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertTrue(DataManager.grant_subscription(70, 'go', 17))
        expiry = datetime.fromisoformat(
            data_manager.user_data[70]['subscription']['expires_at']
        )
        self.assertAlmostEqual(
            (expiry - before).total_seconds(), timedelta(days=17).total_seconds(), delta=2
        )


    def test_grant_rolls_back_when_save_fails(self):
        with patch.object(DataManager, 'save_user_data', return_value=False):
            self.assertFalse(DataManager.grant_subscription(73, 'pro', 9))
        self.assertNotIn(73, data_manager.user_data)
        self.assertFalse(DataManager.has_active_subscription(73))

    def test_delete_subscription_retains_non_subscription_data(self):
        with patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertTrue(DataManager.grant_subscription(74, 'pro', 8))
        data_manager.user_data[74]['hosted_accounts'] = {'111': {'name': 'retained'}}

        with patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertTrue(DataManager.delete_subscription(74))

        info = data_manager.user_data[74]
        self.assertEqual(info['hosted_accounts'], {'111': {'name': 'retained'}})
        for key in ('subscription', 'is_vip', 'vip_expiry', 'vip_added', 'vip_days'):
            self.assertNotIn(key, info)
        self.assertFalse(DataManager.has_active_subscription(74))

    def test_delete_rolls_back_when_save_fails(self):
        with patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertTrue(DataManager.grant_subscription(75, 'go', 6))
        previous = copy.deepcopy(data_manager.user_data[75])

        with patch.object(DataManager, 'save_user_data', return_value=False):
            self.assertFalse(DataManager.delete_subscription(75))

        self.assertEqual(data_manager.user_data[75], previous)
        self.assertTrue(DataManager.has_active_subscription(75))

    def test_invalid_days_and_admin_targets_are_rejected(self):
        with patch.object(DataManager, 'save_user_data', return_value=True):
            self.assertFalse(DataManager.grant_subscription(76, 'go', 0))
        with patch.object(DataManager, 'is_admin', return_value=True):
            self.assertFalse(DataManager.grant_subscription(76, 'go', 1))
            self.assertFalse(DataManager.delete_subscription(76))


if __name__ == '__main__':
    unittest.main()
