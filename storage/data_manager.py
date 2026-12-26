# 项目由小辞t.me/APL520与Claude共同开发支持二改



import json
import os
import logging
import shutil
import tempfile
import threading
import copy
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import settings as config
from localization import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES, normalize_language
from user_timezones import SUPPORTED_TIMEZONES, default_timezone

logger = logging.getLogger(__name__)

ADMIN_IDS = config.ADMIN_IDS
DATA_FILE = config.DATA_FILE
USER_DATA_SCHEMA_VERSION = 1
PLAN_NAMES = {'go': 'GO', 'plus': 'PLUS', 'pro': 'PRO'}
# 公益版没有价格目录，管理员未指定席位时使用这里的默认值。
DEFAULT_PLAN_QUOTAS = {'go': 2, 'plus': 10}
_data_lock = threading.RLock()

user_data: Dict[int, Dict] = {}
data_load_succeeded = False

subscription_expiry_index: Dict[int, float] = {}


class UnsupportedSchemaError(ValueError):
    pass


class DataManager:
    """数据管理类"""

    @staticmethod
    def is_data_ready() -> bool:
        """Return whether runtime user data was loaded successfully."""
        return bool(data_load_succeeded)

    SUBSCRIPTION_BADGES = {
        'go': '🥉',
        'plus': '🥈',
        'pro': '🥇',
        'admin': '👑',
    }

    @staticmethod
    def get_subscription_badge(plan_id: str) -> str:
        """返回套餐等级标识；皇冠仅用于管理员。"""
        return DataManager.SUBSCRIPTION_BADGES.get(str(plan_id).lower(), '✦')

    @staticmethod
    def _default_data() -> Dict:
        return {
            'schema_version': USER_DATA_SCHEMA_VERSION,
            'system_settings': {
                'expiry_reminder_days': 3,
                'login_unlock_reminder_schedule': {
                    'count': 1,
                    'offsets_seconds': [120],
                },
                'created_time': datetime.now().isoformat()
            }
        }

    @staticmethod
    def _backup_data_file(reason: str = "invalid") -> str:
        if not os.path.exists(DATA_FILE):
            return ""

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_path = f"{DATA_FILE}.{reason}.{timestamp}.backup"
        suffix = 1
        while os.path.exists(backup_path):
            backup_path = f"{DATA_FILE}.{reason}.{timestamp}.{suffix}.backup"
            suffix += 1

        shutil.copy2(DATA_FILE, backup_path)
        logger.info(f"用户数据备份已创建: {backup_path}")
        return backup_path
    
    @staticmethod
    def load_user_data() -> bool:
        """加载当前 schema 的用户数据；旧格式必须先由离线迁移工具处理。"""
        global user_data, data_load_succeeded
        data_load_succeeded = False
        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    loaded_data = json.load(f)
                if not isinstance(loaded_data, dict):
                    raise ValueError('用户数据文件顶层必须是对象')
                if loaded_data.get('schema_version') != USER_DATA_SCHEMA_VERSION:
                    raise UnsupportedSchemaError(
                        '用户数据 schema 不受支持，请先运行 migrate_runtime_data.py --apply'
                    )

                user_data = {}
                for key, value in loaded_data.items():
                    if key in {'schema_version', 'system_settings'}:
                        user_data[key] = value
                    else:
                        try:
                            user_id = int(key)
                            if not isinstance(value, dict):
                                raise ValueError(f'用户 {key} 的数据必须是对象')
                            legacy_fields = {
                                'is_vip', 'vip_expiry', 'vip_added', 'vip_days',
                            }.intersection(value)
                            if legacy_fields:
                                raise ValueError(
                                    f'用户 {key} 仍包含旧 VIP 字段: '
                                    + ', '.join(sorted(legacy_fields))
                                )
                            user_data[user_id] = value
                        except (TypeError, ValueError) as error:
                            if str(key).isdigit():
                                raise
                            raise ValueError(f'未知用户数据键: {key}') from error
                
                for legacy_key in ('subscription_catalog', 'subscription_periods', 'payment_orders', 'vip_prices'):
                    user_data.pop(legacy_key, None)
                user_count = len([k for k in user_data.keys() if isinstance(k, int)])
                logger.info(f"✅ 已加载 {user_count} 个用户数据")
                DataManager.rebuild_subscription_index()
                data_load_succeeded = True
                return True
            else:
                user_data = DataManager._default_data()
                data_load_succeeded = True
                DataManager.save_user_data()
                DataManager.rebuild_subscription_index()
                logger.debug("📝 用户数据文件不存在，已创建空数据")
                return True
        except UnsupportedSchemaError as e:
            logger.error(f"❌ 加载用户数据失败: {str(e)}")
            user_data = DataManager._default_data()
            DataManager.rebuild_subscription_index()
            data_load_succeeded = False
            return False
        except Exception as e:
            logger.error(f"❌ 加载用户数据失败: {str(e)}")
            try:
                DataManager._backup_data_file("load-failed")
            except Exception as backup_error:
                logger.error(f"❌ 备份数据文件失败: {str(backup_error)}")
            user_data = DataManager._default_data()
            DataManager.rebuild_subscription_index()
            data_load_succeeded = False
            return False
    
    @staticmethod
    def save_user_data():
        """保存用户数据 - 修复版本"""
        tmp_path = None
        try:
            if not data_load_succeeded:
                logger.error("拒绝保存用户数据：load_user_data() 尚未成功完成")
                return False

            save_data = {'schema_version': USER_DATA_SCHEMA_VERSION}
            
            for key, value in user_data.items():
                if isinstance(key, int):
                    legacy_fields = {
                        'is_vip', 'vip_expiry', 'vip_added', 'vip_days',
                    }.intersection(value)
                    if legacy_fields:
                        raise ValueError(
                            f'用户 {key} 仍包含旧 VIP 字段: '
                            + ', '.join(sorted(legacy_fields))
                        )
                    save_data[str(key)] = value
                else:
                    save_data[key] = value
            
            data_dir = os.path.dirname(os.path.abspath(DATA_FILE)) or "."
            os.makedirs(data_dir, exist_ok=True)
            fd, tmp_path = tempfile.mkstemp(
                prefix=os.path.basename(DATA_FILE) + ".",
                suffix=".tmp",
                dir=data_dir,
                text=True
            )

            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())

            os.replace(tmp_path, DATA_FILE)
            tmp_path = None
            logger.info("✅ 用户数据已保存")
            return True
        except Exception as e:
            logger.error(f"❌ 保存用户数据失败: {str(e)}")
            if tmp_path:
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass
            return False
    

    @staticmethod
    def rebuild_subscription_index():
        """重建活跃订阅到期索引。"""
        global subscription_expiry_index
        subscription_expiry_index = {}
        now_ts = datetime.now().timestamp()
        for key, info in user_data.items():
            if not isinstance(key, int):
                continue
            if not info:
                continue
            subscription = info.get('subscription') or {}
            expiry_str = subscription.get('expires_at')
            if not expiry_str:
                continue
            try:
                expiry_ts = datetime.fromisoformat(expiry_str).timestamp()
            except Exception:
                continue
            if expiry_ts > now_ts:
                subscription_expiry_index[key] = expiry_ts

    @staticmethod
    def _set_subscription_index(
        user_id: int, expiry_date: datetime, active: bool = True
    ) -> None:
        """更新单个用户的活跃订阅索引。"""
        global subscription_expiry_index
        if not isinstance(user_id, int):
            return
        if not active:
            subscription_expiry_index.pop(user_id, None)
            return
        try:
            subscription_expiry_index[user_id] = expiry_date.timestamp()
        except Exception:
            return

    @staticmethod
    def iter_subscription_users():
        """遍历活跃订阅用户。"""
        global subscription_expiry_index
        if not subscription_expiry_index:
            DataManager.rebuild_subscription_index()
        for user_id, expiry_ts in list(subscription_expiry_index.items()):
            yield user_id, datetime.fromtimestamp(expiry_ts)
    @staticmethod
    def is_admin(user_id: int) -> bool:
        """检查是否为管理员"""
        return user_id in ADMIN_IDS

    @staticmethod
    def get_user_language(user_id: int) -> str:
        """Return a persisted supported language, falling back without writing."""
        info = user_data.get(int(user_id), {})
        language = info.get('language') if isinstance(info, dict) else None
        return language if language in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE

    @staticmethod
    def has_user_language(user_id: int) -> bool:
        info = user_data.get(int(user_id), {})
        return isinstance(info, dict) and info.get('language') in SUPPORTED_LANGUAGES

    @staticmethod
    def initialize_user_language(user_id: int, telegram_language_code=None) -> bool:
        """Persist an inferred language once; never overwrite a user's choice."""
        if not data_load_succeeded:
            return True
        user_id = int(user_id)
        if DataManager.has_user_language(user_id):
            return True
        existed = user_id in user_data
        previous = copy.deepcopy(user_data.get(user_id)) if existed else None
        info = user_data.setdefault(user_id, {})
        info['language'] = normalize_language(telegram_language_code)
        if DataManager.save_user_data():
            return True
        if existed:
            user_data[user_id] = previous
        else:
            user_data.pop(user_id, None)
        return False

    @staticmethod
    def set_user_language(user_id: int, language: str) -> bool:
        """Atomically persist an explicit language selection."""
        if language not in SUPPORTED_LANGUAGES:
            return False
        user_id = int(user_id)
        existed = user_id in user_data
        previous = copy.deepcopy(user_data.get(user_id)) if existed else None
        info = user_data.setdefault(user_id, {})
        info['language'] = language
        if DataManager.save_user_data():
            return True
        if existed:
            user_data[user_id] = previous
        else:
            user_data.pop(user_id, None)
        return False

    @staticmethod
    def get_user_timezone(user_id: int) -> str:
        """Return an explicit timezone, or infer a default from UI language."""
        info = user_data.get(int(user_id), {})
        selected = info.get('timezone') if isinstance(info, dict) else None
        if selected in SUPPORTED_TIMEZONES:
            return selected
        return default_timezone(DataManager.get_user_language(user_id))

    @staticmethod
    def set_user_timezone(user_id: int, timezone_name: str) -> bool:
        """Atomically persist an explicit supported timezone selection."""
        if timezone_name not in SUPPORTED_TIMEZONES:
            return False
        user_id = int(user_id)
        existed = user_id in user_data
        previous = copy.deepcopy(user_data.get(user_id)) if existed else None
        info = user_data.setdefault(user_id, {})
        info['timezone'] = timezone_name
        if DataManager.save_user_data():
            return True
        if existed:
            user_data[user_id] = previous
        else:
            user_data.pop(user_id, None)
        return False
    
    @staticmethod
    def has_active_subscription(user_id: int) -> bool:
        """检查历史订阅记录是否仍有效；公益访问权限由 AccountManager 独立开放。"""
        global subscription_expiry_index
        ts = subscription_expiry_index.get(user_id)
        if ts is not None:
            return datetime.now().timestamp() < ts
        if user_id not in user_data:
            return False
        user_info = user_data[user_id]
        subscription_expiry = (user_info.get('subscription') or {}).get('expires_at')
        if subscription_expiry:
            try:
                expiry_ts = datetime.fromisoformat(subscription_expiry).timestamp()
                if expiry_ts > datetime.now().timestamp():
                    subscription_expiry_index[user_id] = expiry_ts
                    return True
                return False
            except (TypeError, ValueError):
                return False
        return False


    @staticmethod
    def get_subscription(user_id: int, include_inactive: bool = False) -> Optional[Dict]:
        if DataManager.is_admin(user_id):
            return {'plan_id': 'admin', 'plan_name': 'Admin', 'quota': None, 'active': True}
        info = user_data.get(user_id, {})
        subscription = copy.deepcopy(info.get('subscription') or {})
        if not subscription:
            return None
        try:
            active = datetime.fromisoformat(subscription['expires_at']) > datetime.now()
        except (KeyError, TypeError, ValueError):
            active = False
        subscription['active'] = active
        subscription['plan_name'] = PLAN_NAMES.get(
            subscription.get('plan_id'), subscription.get('plan_id', '')
        )
        return subscription if active or include_inactive else None

    @staticmethod
    def get_hosting_quota(user_id: int) -> Optional[int]:
        subscription = DataManager.get_subscription(user_id)
        return subscription.get('quota') if subscription else 0

    @staticmethod
    def _is_quota_downgrade(old_quota: Optional[int], new_quota: Optional[int]) -> bool:
        """Return whether a quota change reduces the number of hosted accounts."""
        old_score = float('inf') if old_quota is None else int(old_quota)
        new_score = float('inf') if new_quota is None else int(new_quota)
        return new_score < old_score

    @staticmethod
    def apply_subscription(user_id: int, plan_id: str, quota: Optional[int], days: int = 30) -> bool:
        """管理员发放或续期订阅：立即生效，不涉及价格或待生效计划。"""
        try:
            user_id = int(user_id)
            days = int(days)
        except (TypeError, ValueError):
            return False
        if user_id <= 0 or days <= 0 or DataManager.is_admin(user_id):
            return False
        plan_id = str(plan_id).lower()
        if plan_id not in PLAN_NAMES:
            return False
        if plan_id == 'pro':
            quota = None
        else:
            if quota is None:
                quota = DEFAULT_PLAN_QUOTAS[plan_id]
            try:
                quota = int(quota)
            except (TypeError, ValueError):
                return False
            if quota <= 0:
                return False

        now = datetime.now()
        info = user_data.setdefault(user_id, {})
        current = DataManager.get_subscription(user_id, include_inactive=True)
        active = bool(current and current.get('active'))
        base = datetime.fromisoformat(current['expires_at']) if active else now
        expiry = base + timedelta(days=days)
        is_downgrade = bool(current) and DataManager._is_quota_downgrade(current.get('quota'), quota)
        info['subscription'] = {
            'plan_id': plan_id,
            'quota': quota,
            'starts_at': current['starts_at'] if active and current.get('starts_at') else now.isoformat(),
            'expires_at': expiry.isoformat(),
            'selected_accounts': [] if is_downgrade else list((current or {}).get('selected_accounts', [])),
            'selection_required': is_downgrade,
        }
        info['last_updated'] = now.isoformat()
        DataManager._set_subscription_index(user_id, expiry, True)
        return True

    @staticmethod
    def grant_subscription(
        user_id: int, plan_id: str, days: int, quota: Optional[int] = None
    ) -> bool:
        """Apply and persist an administrator grant, rolling memory back on failure."""
        try:
            user_id = int(user_id)
            days = int(days)
        except (TypeError, ValueError):
            return False
        if user_id <= 0 or days <= 0 or DataManager.is_admin(user_id):
            return False

        existed = user_id in user_data
        previous = copy.deepcopy(user_data.get(user_id)) if existed else None
        try:
            if not DataManager.apply_subscription(user_id, plan_id, quota, days=days):
                raise ValueError("invalid subscription grant")
            if not DataManager.save_user_data():
                raise OSError("failed to persist subscription grant")
            return True
        except (ArithmeticError, OSError, OverflowError, TypeError, ValueError):
            if not existed:
                user_data.pop(user_id, None)
            else:
                user_data[user_id] = previous
            DataManager.rebuild_subscription_index()
            return False

    @staticmethod
    def get_subscription_user_ids() -> List[int]:
        return [
            user_id for user_id, info in user_data.items()
            if isinstance(user_id, int) and isinstance(info, dict) and info.get('subscription')
        ]

    @staticmethod
    def get_all_user_ids() -> List[int]:
        """Return all locally persisted user IDs without exposing mutable user data."""
        return sorted(user_id for user_id in user_data if isinstance(user_id, int))

    @staticmethod
    def set_selected_accounts(
        user_id: int, phones: List[str], finalize: bool = True
    ) -> bool:
        info = user_data.get(int(user_id), {})
        subscription = info.get('subscription')
        if not subscription:
            return False
        normalized = []
        for phone in phones:
            digits = ''.join(char for char in str(phone) if char.isdigit())
            if digits and digits not in normalized:
                normalized.append(digits)
        quota = subscription.get('quota')
        if quota is not None and len(normalized) > int(quota):
            return False
        subscription['selected_accounts'] = normalized
        subscription['selection_required'] = not finalize
        return DataManager.save_user_data()

    @staticmethod
    def get_raw_subscription_snapshot(user_id: int) -> Optional[Dict]:
        """Return the persisted subscription exactly as stored for transaction CAS."""
        info = user_data.get(int(user_id))
        if not isinstance(info, dict) or not isinstance(info.get('subscription'), dict):
            return None
        return copy.deepcopy(info['subscription'])

    @staticmethod
    def subscription_snapshots_match(snapshots: Dict[int, Optional[Dict]]) -> bool:
        return all(
            DataManager.get_raw_subscription_snapshot(int(user_id)) == snapshot
            for user_id, snapshot in snapshots.items()
        )

    @staticmethod
    def restore_subscription_snapshots(
        snapshots: Dict[int, Optional[Dict]]
    ) -> bool:
        """Restore transfer-owned subscription changes with one durable save."""
        with _data_lock:
            previous = {
                int(user_id): copy.deepcopy(user_data.get(int(user_id)))
                for user_id in snapshots
            }
            try:
                for raw_user_id, snapshot in snapshots.items():
                    user_id = int(raw_user_id)
                    info = user_data.setdefault(user_id, {})
                    if snapshot is None:
                        info.pop('subscription', None)
                    else:
                        info['subscription'] = copy.deepcopy(snapshot)
                DataManager.rebuild_subscription_index()
                if DataManager.save_user_data():
                    return True
            except Exception:
                logger.exception("恢复账户转移订阅快照失败")
            for user_id, snapshot in previous.items():
                if snapshot is None:
                    user_data.pop(user_id, None)
                else:
                    user_data[user_id] = snapshot
            DataManager.rebuild_subscription_index()
            return False

    @staticmethod
    def transfer_selected_account(
        from_user_id: int,
        to_user_id: int,
        phone: str,
        expected_snapshots: Dict[int, Optional[Dict]],
        target_hosted_phones: List[str],
    ) -> bool:
        """Move a finite-plan seat between owners using compare-and-save semantics."""
        digits = ''.join(char for char in str(phone) if char.isdigit())
        if not digits:
            return False
        with _data_lock:
            if not DataManager.subscription_snapshots_match(expected_snapshots):
                return False
            previous = {
                int(user_id): copy.deepcopy(user_data.get(int(user_id)))
                for user_id in expected_snapshots
            }
            try:
                source = (user_data.get(int(from_user_id), {}) or {}).get('subscription')
                if isinstance(source, dict) and source.get('quota') is not None:
                    source['selected_accounts'] = [
                        item for item in source.get('selected_accounts') or []
                        if ''.join(char for char in str(item) if char.isdigit()) != digits
                    ]

                target = (user_data.get(int(to_user_id), {}) or {}).get('subscription')
                if isinstance(target, dict) and target.get('quota') is not None:
                    quota = int(target['quota'])
                    hosted = []
                    for item in target_hosted_phones:
                        normalized = ''.join(char for char in str(item) if char.isdigit())
                        if normalized and normalized not in hosted:
                            hosted.append(normalized)
                    if digits not in hosted:
                        hosted.append(digits)
                    selected = []
                    for item in target.get('selected_accounts') or []:
                        normalized = ''.join(char for char in str(item) if char.isdigit())
                        if normalized in hosted and normalized not in selected:
                            selected.append(normalized)
                    if target.get('selection_required'):
                        selected = sorted(hosted)
                    elif digits not in selected:
                        selected.append(digits)
                    if len(selected) > quota:
                        raise ValueError('target subscription quota changed during transfer')
                    target['selected_accounts'] = selected
                    target['selection_required'] = False

                if DataManager.save_user_data():
                    return True
            except Exception:
                logger.exception("保存账户转移订阅席位失败")
            for user_id, snapshot in previous.items():
                if snapshot is None:
                    user_data.pop(user_id, None)
                else:
                    user_data[user_id] = snapshot
            DataManager.rebuild_subscription_index()
            return False

    @staticmethod
    def reconcile_selected_accounts(hosted_by_user: Dict[int, List[str]]) -> bool:
        """Prune historical subscription seats that no longer have a hosted session."""
        with _data_lock:
            previous = {}
            changed = False
            for raw_user_id, hosted in hosted_by_user.items():
                user_id = int(raw_user_id)
                info = user_data.get(user_id)
                subscription = info.get('subscription') if isinstance(info, dict) else None
                if not isinstance(subscription, dict) or subscription.get('quota') is None:
                    continue
                allowed = {
                    ''.join(char for char in str(item) if char.isdigit())
                    for item in hosted
                }
                normalized = []
                for item in subscription.get('selected_accounts') or []:
                    digits = ''.join(char for char in str(item) if char.isdigit())
                    if digits in allowed and digits not in normalized:
                        normalized.append(digits)
                if normalized != list(subscription.get('selected_accounts') or []):
                    previous[user_id] = copy.deepcopy(info)
                    subscription['selected_accounts'] = normalized
                    changed = True
            if not changed:
                return True
            if DataManager.save_user_data():
                return True
            for user_id, snapshot in previous.items():
                user_data[user_id] = snapshot
            return False
    
    @staticmethod
    def delete_subscription(user_id: int) -> bool:
        """Delete subscription entitlement while retaining the user's hosted accounts."""
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return False
        if user_id <= 0 or DataManager.is_admin(user_id):
            return False

        info = user_data.get(user_id)
        has_entitlement = isinstance(info, dict) and bool(info.get('subscription'))
        if not has_entitlement:
            return False

        previous = copy.deepcopy(info)
        try:
            info.pop('subscription', None)
            info['last_updated'] = datetime.now().isoformat()
            DataManager._set_subscription_index(user_id, datetime.now(), active=False)
            if not DataManager.save_user_data():
                raise OSError("failed to persist subscription deletion")
            logger.info("✅ 已删除用户订阅: %s", user_id)
            return True
        except Exception as error:
            user_data[user_id] = previous
            DataManager.rebuild_subscription_index()
            logger.error("❌ 删除用户订阅失败: %s", error)
            return False

    @staticmethod
    def delete_user_data(user_id: int) -> bool:
        """删除用户全部数据，并同步刷新订阅索引。"""
        missing = object()
        removed = missing
        try:
            removed = user_data.pop(user_id, missing)
            DataManager._set_subscription_index(user_id, datetime.now(), active=False)
            if removed is missing:
                return True
            if not DataManager.save_user_data():
                user_data[user_id] = removed
                DataManager.rebuild_subscription_index()
                return False
            logger.info(f"🧹 已删除用户数据: {user_id}")
            return True
        except Exception as e:
            if removed is not missing:
                user_data[user_id] = removed
                DataManager.rebuild_subscription_index()
            logger.error(f"❌ 删除用户数据失败: {str(e)}")
            return False
    
    @staticmethod
    def get_all_subscription_users() -> List[Dict]:
        """获取仍保留历史订阅记录的用户信息。"""
        subscription_users = []
        for user_id, user_info in user_data.items():
            if isinstance(user_id, int) and DataManager.has_active_subscription(user_id):
                subscription = user_info.get('subscription') or {}
                try:
                    expiry_date = datetime.fromisoformat(subscription['expires_at'])
                except (KeyError, TypeError, ValueError):
                    continue
                try:
                    starts_at = datetime.fromisoformat(subscription['starts_at'])
                    total_days = max(0, (expiry_date - starts_at).days)
                except (KeyError, TypeError, ValueError):
                    total_days = 0
                subscription_users.append({
                    'user_id': user_id,
                    'expiry': expiry_date,
                    'days_left': (expiry_date - datetime.now()).days,
                    'total_days': total_days,
                    'added_date': subscription.get('starts_at', '未知')
                })
        return subscription_users

    @staticmethod
    def get_expiring_subscription_users(days_before: int = 3) -> List[Dict]:
        """获取即将到期的订阅用户。"""
        expiring_users: List[Dict] = []
        current_time = datetime.now()

        for user_id, expiry_date in DataManager.iter_subscription_users():
            days_left = (expiry_date - current_time).days
            if 0 <= days_left <= days_before:
                subscription = (user_data.get(user_id, {}).get('subscription') or {})
                try:
                    starts_at = datetime.fromisoformat(subscription['starts_at'])
                    total_days = max(0, (expiry_date - starts_at).days)
                except (KeyError, TypeError, ValueError):
                    total_days = 0
                expiring_users.append({
                    'user_id': user_id,
                    'expiry': expiry_date,
                    'days_left': days_left,
                    'total_days': total_days,
                })

        return expiring_users

    
    @staticmethod
    def set_expiry_reminder_days(days: int):
        """设置到期提醒天数"""
        try:
            if 'system_settings' not in user_data:
                user_data['system_settings'] = {}
            
            user_data['system_settings']['expiry_reminder_days'] = days
            if not DataManager.save_user_data():
                return False
            logger.info(f"✅ 已设置到期提醒天数: {days}天")
            return True
        except Exception as e:
            logger.error(f"❌ 设置到期提醒天数失败: {str(e)}")
            return False
    
    @staticmethod
    def get_expiry_reminder_days():
        """获取到期提醒天数"""
        if 'system_settings' in user_data:
            return user_data['system_settings'].get('expiry_reminder_days', 3)
        return 3

    @staticmethod
    def get_login_unlock_reminder_schedule() -> Dict:
        settings = user_data.get('system_settings') or {}
        stored = settings.get('login_unlock_reminder_schedule') or {}
        try:
            count = int(stored.get('count', 1))
            offsets = [int(value) for value in stored.get('offsets_seconds', [120])]
        except (AttributeError, TypeError, ValueError):
            return {'count': 1, 'offsets_seconds': [120]}
        if (
            count < 1 or count > 5 or len(offsets) != count
            or any(value <= 0 for value in offsets)
            or any(value > 43200 * 60 for value in offsets)
            or any(value % 60 for value in offsets[:-1])
            or (offsets and offsets[-1] >= 60 and offsets[-1] % 60)
            or any(left <= right for left, right in zip(offsets, offsets[1:]))
        ):
            return {'count': 1, 'offsets_seconds': [120]}
        return {'count': count, 'offsets_seconds': offsets}

    @staticmethod
    def set_login_unlock_reminder_schedule(count: int, offsets_seconds: List[int]) -> bool:
        try:
            count = int(count)
            offsets = [int(value) for value in offsets_seconds]
        except (TypeError, ValueError):
            return False
        if (
            count < 1 or count > 5 or len(offsets) != count
            or any(value <= 0 for value in offsets)
            or any(value > 43200 * 60 for value in offsets)
            or any(value % 60 for value in offsets[:-1])
            or (offsets and offsets[-1] >= 60 and offsets[-1] % 60)
            or any(left <= right for left, right in zip(offsets, offsets[1:]))
        ):
            return False
        previous = copy.deepcopy(user_data.get('system_settings'))
        settings = user_data.setdefault('system_settings', {})
        settings['login_unlock_reminder_schedule'] = {
            'count': count,
            'offsets_seconds': offsets,
        }
        if DataManager.save_user_data():
            return True
        if previous is None:
            user_data.pop('system_settings', None)
        else:
            user_data['system_settings'] = previous
        return False

    @staticmethod
    def get_login_unlock_reminders(user_id: int) -> Dict:
        info = user_data.get(int(user_id), {})
        records = info.get('login_unlock_reminders') if isinstance(info, dict) else None
        return copy.deepcopy(records) if isinstance(records, dict) else {}

    @staticmethod
    def set_login_unlock_reminders(user_id: int, records: Dict) -> bool:
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return False
        existed = user_id in user_data
        previous = copy.deepcopy(user_data.get(user_id)) if existed else None
        info = user_data.setdefault(user_id, {})
        if records:
            info['login_unlock_reminders'] = copy.deepcopy(records)
        else:
            info.pop('login_unlock_reminders', None)
        info['last_updated'] = datetime.now().isoformat()
        if DataManager.save_user_data():
            return True
        if existed:
            user_data[user_id] = previous
        else:
            user_data.pop(user_id, None)
        return False

    @staticmethod
    def iter_login_unlock_reminder_users() -> List[int]:
        return sorted(
            user_id for user_id, info in user_data.items()
            if isinstance(user_id, int)
            and isinstance(info, dict)
            and isinstance(info.get('login_unlock_reminders'), dict)
            and info['login_unlock_reminders']
        )

    @staticmethod
    def get_login_code_request_timestamps(user_id: int) -> List[float]:
        info = user_data.get(int(user_id), {})
        stored = (
            info.get('login_code_request_timestamps')
            if isinstance(info, dict) else None
        )
        if not isinstance(stored, list):
            return []
        timestamps = []
        for value in stored:
            try:
                timestamp = float(value)
            except (TypeError, ValueError):
                continue
            if math.isfinite(timestamp):
                timestamps.append(timestamp)
        return sorted(timestamps)

    @staticmethod
    def set_login_code_request_timestamps(
        user_id: int, timestamps: List[float]
    ) -> bool:
        try:
            user_id = int(user_id)
            normalized = sorted(
                float(value) for value in timestamps
                if math.isfinite(float(value))
            )
        except (TypeError, ValueError, OverflowError):
            return False

        existed = user_id in user_data
        previous = copy.deepcopy(user_data.get(user_id)) if existed else None
        info = user_data.setdefault(user_id, {})
        if normalized:
            info['login_code_request_timestamps'] = normalized
        else:
            info.pop('login_code_request_timestamps', None)

        if existed and info == previous:
            return True
        if not existed and not info:
            user_data.pop(user_id, None)
            return True
        if DataManager.save_user_data():
            return True
        if existed:
            user_data[user_id] = previous
        else:
            user_data.pop(user_id, None)
        return False

    @staticmethod
    def iter_login_code_request_rate_users() -> List[int]:
        return sorted(
            user_id for user_id, info in user_data.items()
            if isinstance(user_id, int)
            and isinstance(info, dict)
            and isinstance(info.get('login_code_request_timestamps'), list)
            and info['login_code_request_timestamps']
        )

    @staticmethod
    def was_expiry_reminder_sent(user_id: int, expiry: datetime) -> bool:
        subscription = (user_data.get(int(user_id), {}).get('subscription') or {})
        reminder = subscription.get('expiry_reminder') or {}
        return reminder.get('expires_at') == expiry.isoformat()

    @staticmethod
    def mark_expiry_reminder_sent(
        user_id: int, expiry: datetime, days_left: int
    ) -> bool:
        info = user_data.get(int(user_id), {})
        subscription = info.get('subscription')
        if not isinstance(subscription, dict):
            return False
        previous = copy.deepcopy(subscription.get('expiry_reminder'))
        subscription['expiry_reminder'] = {
            'expires_at': expiry.isoformat(),
            'days_left': int(days_left),
            'sent_at': datetime.now().isoformat(),
        }
        if DataManager.save_user_data():
            return True
        if previous is None:
            subscription.pop('expiry_reminder', None)
        else:
            subscription['expiry_reminder'] = previous
        return False

def _synchronized_static_method(method):
    def synchronized(*args, **kwargs):
        with _data_lock:
            return method(*args, **kwargs)
    synchronized.__name__ = method.__name__
    synchronized.__doc__ = method.__doc__
    return staticmethod(synchronized)


for _method_name in (
    "load_user_data", "save_user_data",
    "grant_subscription", "delete_subscription",
    "delete_user_data",
    "set_expiry_reminder_days",
    "set_login_unlock_reminder_schedule", "set_login_unlock_reminders",
    "set_login_code_request_timestamps",
    "apply_subscription",
    "set_selected_accounts",
    "initialize_user_language", "set_user_language", "set_user_timezone",
    "mark_expiry_reminder_sent",
):
    setattr(DataManager, _method_name, _synchronized_static_method(getattr(DataManager, _method_name)))
