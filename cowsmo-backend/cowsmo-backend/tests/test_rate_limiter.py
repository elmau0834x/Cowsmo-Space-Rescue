import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from app.core import rate_limiter
from app.core.config import settings


class AtomicBucketCollection:
    def __init__(self):
        self.lock = threading.Lock()
        self.records = {}

    def find_one_and_update(self, query, update, upsert=False, return_document=None, **kwargs):
        with self.lock:
            bucket_id = query["_id"]
            record = self.records.get(bucket_id)
            if record is None:
                if not upsert:
                    return None
                record = {"_id": bucket_id, "count": 0}
                record.update(update.get("$setOnInsert", {}))
                self.records[bucket_id] = record
            record["count"] += update["$inc"]["count"]
            return dict(record)


class RateLimiterTests(unittest.TestCase):
    def setUp(self):
        self.collection = AtomicBucketCollection()
        self.db_patch = patch.object(rate_limiter, "db", SimpleNamespace(rate_limit_buckets=self.collection))
        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)
        self.key_patch = patch.object(settings, "rate_limit_hmac_key", "k" * 40)
        self.key_patch.start()
        self.addCleanup(self.key_patch.stop)
        self.proxy_patch = patch.object(settings, "trusted_proxy_cidrs", "")
        self.proxy_patch.start()
        self.addCleanup(self.proxy_patch.stop)
        self.policy_patch = patch.object(settings, "rate_limit_policies_json", None)
        self.policy_patch.start()
        self.addCleanup(self.policy_patch.stop)
        rate_limiter._policies.cache_clear()
        rate_limiter._trusted_networks.cache_clear()
        self.addCleanup(rate_limiter._policies.cache_clear)
        self.addCleanup(rate_limiter._trusted_networks.cache_clear)

    @staticmethod
    def request(peer="192.0.2.10", forwarded=""):
        headers = {"x-forwarded-for": forwarded} if forwarded else {}
        return SimpleNamespace(client=SimpleNamespace(host=peer), headers=headers)

    def test_untrusted_forwarded_header_is_ignored(self):
        request = self.request(peer="192.0.2.10", forwarded="198.51.100.8")
        self.assertEqual(rate_limiter.client_ip(request), "192.0.2.10/32")

    def test_configured_trusted_proxy_uses_forwarded_client(self):
        with patch.object(settings, "trusted_proxy_cidrs", "10.0.0.0/8"):
            rate_limiter._trusted_networks.cache_clear()
            request = self.request(peer="10.0.0.8", forwarded="198.51.100.8")
            self.assertEqual(rate_limiter.client_ip(request), "198.51.100.8/32")
        rate_limiter._trusted_networks.cache_clear()

    def test_hmac_bucket_does_not_store_sensitive_identifiers(self):
        request = self.request()
        rate_limiter.enforce_rate_limit(request, "login", {"account": "person@example.com"})
        rate_limiter.enforce_rate_limit(request, "verification", {"token": "one-time-secret-token"})
        serialized_ids = " ".join(self.collection.records)
        self.assertNotIn("person@example.com", serialized_ids)
        self.assertNotIn("192.0.2.10", serialized_ids)
        self.assertNotIn("one-time-secret-token", serialized_ids)

    def test_limit_returns_429_and_retry_after(self):
        with patch.object(settings, "rate_limit_policies_json",
                          '{"register":{"window_seconds":60,"limits":{"ip":1}}}'):
            rate_limiter._policies.cache_clear()
            request = self.request()
            rate_limiter.enforce_rate_limit(request, "register")
            with self.assertRaises(HTTPException) as error:
                rate_limiter.enforce_rate_limit(request, "register")
        self.assertEqual(error.exception.status_code, 429)
        self.assertGreaterEqual(int(error.exception.headers["Retry-After"]), 1)

    def test_operation_and_account_buckets_are_separate(self):
        with patch.object(settings, "rate_limit_policies_json",
                          '{"login":{"window_seconds":60,"limits":{"ip":20,"account":1}},'
                          '"recovery":{"window_seconds":60,"limits":{"ip":20,"account":1}}}'):
            rate_limiter._policies.cache_clear()
            request = self.request()
            rate_limiter.enforce_rate_limit(request, "login", {"account": "one@example.com"})
            with self.assertRaises(HTTPException):
                rate_limiter.enforce_rate_limit(request, "login", {"account": "one@example.com"})
            rate_limiter.enforce_rate_limit(request, "login", {"account": "two@example.com"})
            rate_limiter.enforce_rate_limit(request, "recovery", {"account": "one@example.com"})

    def test_limits_are_separated_by_ip_and_account(self):
        with patch.object(settings, "rate_limit_policies_json",
                          '{"login":{"window_seconds":60,"limits":{"ip":1,"account":1}}}'):
            rate_limiter._policies.cache_clear()
            rate_limiter.enforce_rate_limit(self.request("192.0.2.10"), "login", {"account": "one@example.com"})
            with self.assertRaises(HTTPException):
                rate_limiter.enforce_rate_limit(self.request("192.0.2.10"), "login", {"account": "two@example.com"})
            with self.assertRaises(HTTPException):
                rate_limiter.enforce_rate_limit(self.request("192.0.2.11"), "login", {"account": "one@example.com"})

    def test_expired_window_uses_a_new_bucket(self):
        class FrozenDateTime(datetime):
            current = datetime.now().timestamp()

            @classmethod
            def now(cls, tz=None):
                return datetime.fromtimestamp(cls.current, tz)

        with (
            patch.object(settings, "rate_limit_policies_json",
                          '{"register":{"window_seconds":60,"limits":{"ip":1}}}'),
            patch.object(rate_limiter, "datetime", FrozenDateTime),
        ):
            rate_limiter._policies.cache_clear()
            request = self.request()
            rate_limiter.enforce_rate_limit(request, "register")
            FrozenDateTime.current += 60
            rate_limiter.enforce_rate_limit(request, "register")
        self.assertEqual(len(self.collection.records), 2)

    def test_concurrent_requests_do_not_exceed_account_limit(self):
        with patch.object(settings, "rate_limit_policies_json",
                          '{"login":{"window_seconds":60,"limits":{"ip":100,"account":5}}}'):
            rate_limiter._policies.cache_clear()
            request = self.request()

            def attempt():
                try:
                    rate_limiter.enforce_rate_limit(request, "login", {"account": "one@example.com"})
                    return True
                except HTTPException as error:
                    self.assertEqual(error.status_code, 429)
                    return False

            with ThreadPoolExecutor(max_workers=16) as executor:
                outcomes = list(executor.map(lambda _: attempt(), range(20)))
        self.assertEqual(sum(outcomes), 5)

    def test_missing_hmac_key_fails_closed(self):
        with patch.object(settings, "rate_limit_hmac_key", None):
            with self.assertRaises(HTTPException) as error:
                rate_limiter.enforce_rate_limit(self.request(), "register")
        self.assertEqual(error.exception.status_code, 503)

    def test_storage_error_fails_closed(self):
        class BrokenCollection:
            def find_one_and_update(self, *args, **kwargs):
                raise RuntimeError("storage unavailable")

        with patch.object(rate_limiter, "db", SimpleNamespace(rate_limit_buckets=BrokenCollection())):
            with self.assertRaises(HTTPException) as error:
                rate_limiter.enforce_rate_limit(self.request(), "register")
        self.assertEqual(error.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
