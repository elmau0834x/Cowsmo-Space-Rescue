import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from app.api.v1.auth import refresh_token
from app.core.security import hash_token
from app.schemas import RefreshRequest


class RefreshTokenRotationTests(unittest.TestCase):
    def test_valid_refresh_token_is_rotated_conditionally(self):
        now = datetime.now(timezone.utc)
        sessions = MagicMock()
        sessions.find_one.return_value = {
            "_id": "session-1",
            "user_id": "user-1",
            "expires_at": now + timedelta(days=1),
        }
        sessions.update_one.return_value = SimpleNamespace(matched_count=1, modified_count=1)
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1", "role": "user"}

        with (
            patch("app.api.v1.auth.db", SimpleNamespace(refresh_sessions=sessions, users=users)),
            patch("app.api.v1.auth.enforce_rate_limit"),
            patch("app.api.v1.auth.create_refresh_token", return_value="rotated-token"),
            patch("app.api.v1.auth.create_access_token", return_value="access-token"),
        ):
            result = refresh_token(RefreshRequest(refresh_token="old-token"), request=object())

        self.assertEqual(result["refresh_token"], "rotated-token")
        self.assertEqual(sessions.update_one.call_args.args[0]["token_hash"], hash_token("old-token"))
        self.assertEqual(sessions.update_one.call_args.args[0]["revoked_at"], None)
        self.assertIn("$gt", sessions.update_one.call_args.args[0]["expires_at"])
        self.assertEqual(sessions.update_one.call_args.args[1]["$set"]["token_hash"], hash_token("rotated-token"))

    def test_reused_or_expired_refresh_token_is_rejected(self):
        sessions = MagicMock()
        sessions.find_one.return_value = None
        users = MagicMock()

        with (
            patch("app.api.v1.auth.db", SimpleNamespace(refresh_sessions=sessions, users=users)),
            patch("app.api.v1.auth.enforce_rate_limit"),
            self.assertRaises(HTTPException) as error,
        ):
            refresh_token(RefreshRequest(refresh_token="already-used"), request=object())

        self.assertEqual(error.exception.status_code, 401)
        sessions.update_one.assert_not_called()

    def test_previous_token_is_rejected_after_successful_rotation(self):
        now = datetime.now(timezone.utc)
        state = {
            "_id": "session-1",
            "user_id": "user-1",
            "token_hash": hash_token("old-token"),
            "expires_at": now + timedelta(days=1),
            "revoked_at": None,
        }

        class SessionCollection:
            def find_one(self, query):
                if state["token_hash"] == query["token_hash"] and state["revoked_at"] is None:
                    return dict(state)
                return None

            def update_one(self, query, update):
                if state["token_hash"] != query["token_hash"] or state["revoked_at"] is not None:
                    return SimpleNamespace(matched_count=0, modified_count=0)
                state.update(update["$set"])
                return SimpleNamespace(matched_count=1, modified_count=1)

        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1", "role": "user"}
        with (
            patch("app.api.v1.auth.db", SimpleNamespace(refresh_sessions=SessionCollection(), users=users)),
            patch("app.api.v1.auth.enforce_rate_limit"),
            patch("app.api.v1.auth.create_refresh_token", return_value="new-token"),
            patch("app.api.v1.auth.create_access_token", return_value="access-token"),
        ):
            first = refresh_token(RefreshRequest(refresh_token="old-token"), request=object())
            self.assertEqual(first["refresh_token"], "new-token")
            with self.assertRaises(HTTPException) as error:
                refresh_token(RefreshRequest(refresh_token="old-token"), request=object())

        self.assertEqual(error.exception.status_code, 401)

    def test_only_one_concurrent_request_can_rotate_the_same_token(self):
        now = datetime.now(timezone.utc)
        state = {
            "_id": "session-1",
            "user_id": "user-1",
            "token_hash": hash_token("shared-token"),
            "expires_at": now + timedelta(days=1),
            "revoked_at": None,
        }
        lock = threading.Lock()
        both_read = threading.Barrier(2)

        class AtomicSessionCollection:
            def find_one(self, query):
                with lock:
                    result = dict(state) if (
                        state["token_hash"] == query["token_hash"]
                        and state["revoked_at"] is None
                    ) else None
                both_read.wait(timeout=3)
                return result

            def update_one(self, query, update):
                with lock:
                    expected_expiry = query["expires_at"]["$gt"]
                    if not (
                        state["_id"] == query["_id"]
                        and state["token_hash"] == query["token_hash"]
                        and state["revoked_at"] is None
                        and state["expires_at"] > expected_expiry
                    ):
                        return SimpleNamespace(matched_count=0, modified_count=0)
                    state.update(update["$set"])
                    return SimpleNamespace(matched_count=1, modified_count=1)

        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1", "role": "user"}
        session_collection = AtomicSessionCollection()

        with (
            patch("app.api.v1.auth.db", SimpleNamespace(refresh_sessions=session_collection, users=users)),
            patch("app.api.v1.auth.enforce_rate_limit"),
            patch("app.api.v1.auth.create_refresh_token", side_effect=["rotated-a", "rotated-b"]),
            patch("app.api.v1.auth.create_access_token", return_value="access-token"),
            ThreadPoolExecutor(max_workers=2) as executor,
        ):
            futures = [
                executor.submit(refresh_token, RefreshRequest(refresh_token="shared-token"), object())
                for _ in range(2)
            ]
            outcomes = []
            for future in futures:
                try:
                    outcomes.append(future.result(timeout=5))
                except HTTPException as error:
                    outcomes.append(error.status_code)

        self.assertEqual(sum(isinstance(outcome, dict) for outcome in outcomes), 1)
        self.assertEqual(outcomes.count(401), 1)


if __name__ == "__main__":
    unittest.main()
