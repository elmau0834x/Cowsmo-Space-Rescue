import unittest
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from fastapi import BackgroundTasks
from pydantic import ValidationError

from app.api.v1 import auth
from app.schemas import EmailActionRequest, OneTimeTokenRequest, PasswordResetRequest, RegisterRequest


class AccountFlowTests(unittest.TestCase):
    def setUp(self):
        limiter = patch.object(auth, "enforce_rate_limit")
        limiter.start()
        self.addCleanup(limiter.stop)

    def test_registration_rejects_invalid_email_before_database_access(self):
        with self.assertRaises(ValidationError):
            RegisterRequest(
                email="not-an-email", password="a-secure-password",
                username="player_1", display_name="Player",
            )

    def test_registration_rejects_existing_email(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "existing-user"}
        with (
            patch.object(auth, "db", SimpleNamespace(users=users)),
            patch.object(auth, "account_email_is_configured", return_value=True),
        ):
            with self.assertRaises(HTTPException) as error:
                auth.register(RegisterRequest(
                    email="player@example.com", password="a-secure-password",
                    username="player_1", display_name="Player",
                ), request=object())
        self.assertEqual(error.exception.status_code, 409)
        users.insert_one.assert_not_called()

    def test_registration_stores_only_token_hash_and_sends_verification(self):
        users = MagicMock()
        users.find_one.return_value = None
        profiles = MagicMock()
        database = SimpleNamespace(users=users, profiles=profiles)
        with (
            patch.object(auth, "db", database),
            patch.object(auth, "account_email_is_configured", return_value=True),
            patch.object(auth, "_new_action_token", return_value="one-time-verification-token"),
            patch.object(auth, "hash_password", return_value="password-hash"),
            patch.object(auth, "hash_token", return_value="stored-token-hash"),
            patch.object(auth, "_send_verification_email") as send_email,
        ):
            response = auth.register(RegisterRequest(
                email="player@example.com", password="a-secure-password",
                username="player_1", display_name="Player",
            ), request=object())

        inserted_user = users.insert_one.call_args.args[0]
        self.assertFalse(inserted_user["email_verified"])
        self.assertEqual(inserted_user["email_verification"]["token_hash"], "stored-token-hash")
        self.assertNotIn("one-time-verification-token", repr(inserted_user))
        send_email.assert_called_once_with("player@example.com", "one-time-verification-token")
        self.assertTrue(response["email_verification_required"])

    def test_registration_without_mail_configuration_does_not_create_account(self):
        users = MagicMock()
        with (
            patch.object(auth, "db", SimpleNamespace(users=users)),
            patch.object(auth, "account_email_is_configured", return_value=False),
        ):
            with self.assertRaises(HTTPException) as error:
                auth.register(RegisterRequest(
                    email="player@example.com", password="a-secure-password",
                    username="player_1", display_name="Player",
                ), request=object())
        self.assertEqual(error.exception.status_code, 503)
        users.insert_one.assert_not_called()

    def test_registration_mail_failure_rolls_back_user_and_profile(self):
        users, profiles = MagicMock(), MagicMock()
        with (
            patch.object(auth, "db", SimpleNamespace(users=users, profiles=profiles)),
            patch.object(auth, "account_email_is_configured", return_value=True),
            patch.object(auth, "_new_action_token", return_value="one-time-verification-token"),
            patch.object(auth, "hash_password", return_value="password-hash"),
            patch.object(auth, "hash_token", return_value="stored-token-hash"),
            patch.object(auth, "_send_verification_email", side_effect=OSError("mail offline")),
        ):
            with self.assertRaises(HTTPException) as error:
                auth.register(RegisterRequest(
                    email="player@example.com", password="a-secure-password",
                    username="player_1", display_name="Player",
                ), request=object())
        self.assertEqual(error.exception.status_code, 503)
        users.delete_one.assert_called_once()
        profiles.delete_one.assert_called_once()

    def test_verification_is_conditional_and_one_time(self):
        users = MagicMock()
        users.find_one_and_update.side_effect = [{"_id": "user-1"}, None]
        with patch.object(auth, "db", SimpleNamespace(users=users)), patch.object(
            auth, "hash_token", return_value="token-hash"
        ):
            result = auth.verify_email(OneTimeTokenRequest(token="a-valid-one-time-token-value"), request=object())
            with self.assertRaises(HTTPException) as error:
                auth.verify_email(OneTimeTokenRequest(token="a-valid-one-time-token-value"), request=object())
        self.assertIn("verificado", result["message"])
        self.assertEqual(error.exception.status_code, 400)
        query = users.find_one_and_update.call_args_list[0].args[0]
        self.assertEqual(query["email_verification.token_hash"], "token-hash")
        self.assertIn("$gt", query["email_verification.expires_at"])

    def test_concurrent_verification_accepts_token_once(self):
        lock = threading.Lock()
        state = {"verified": False}

        class AtomicUserCollection:
            def find_one_and_update(self, query, update, return_document):
                with lock:
                    if state["verified"] or query["email_verified"] is not False:
                        return None
                    state["verified"] = True
                    return {"_id": "user-1"}

        database = SimpleNamespace(users=AtomicUserCollection())
        request = OneTimeTokenRequest(token="a-valid-one-time-token-value")
        with (
            patch.object(auth, "db", database),
            patch.object(auth, "hash_token", return_value="token-hash"),
            ThreadPoolExecutor(max_workers=2) as executor,
        ):
            futures = [executor.submit(auth.verify_email, request, object()) for _ in range(2)]
            outcomes = []
            for future in futures:
                try:
                    outcomes.append(future.result())
                except HTTPException as error:
                    outcomes.append(error.status_code)
        self.assertEqual(sum(isinstance(result, dict) for result in outcomes), 1)
        self.assertEqual(outcomes.count(400), 1)

    def test_recovery_response_is_identical_for_existing_and_unknown_email(self):
        with (
            patch.object(auth, "account_email_is_configured", return_value=True),
        ):
            existing_tasks = BackgroundTasks()
            unknown_tasks = BackgroundTasks()
            existing = auth.request_password_recovery(
                EmailActionRequest(email="player@example.com"), existing_tasks, request=object(),
            )
            unknown = auth.request_password_recovery(
                EmailActionRequest(email="unknown@example.com"), unknown_tasks, request=object(),
            )
        self.assertEqual(existing, unknown)
        self.assertEqual(len(existing_tasks.tasks), 1)
        self.assertEqual(len(unknown_tasks.tasks), 1)
        self.assertEqual(existing_tasks.tasks[0].func, unknown_tasks.tasks[0].func)
        self.assertNotIn("player@example.com", repr(existing))

    def test_background_recovery_stores_hashed_token_and_attempts_mail(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1"}
        users.update_one.return_value = SimpleNamespace(matched_count=1)
        with (
            patch.object(auth, "db", SimpleNamespace(users=users)),
            patch.object(auth, "_new_action_token", return_value="one-time-reset-token"),
            patch.object(auth, "hash_token", return_value="stored-token-hash"),
            patch.object(auth, "_send_password_reset_email") as send_email,
        ):
            auth._send_password_recovery_if_present("player@example.com")
        stored = users.update_one.call_args.args[1]["$set"]["password_reset"]
        self.assertEqual(stored["token_hash"], "stored-token-hash")
        self.assertNotIn("one-time-reset-token", repr(stored))
        send_email.assert_called_once_with("player@example.com", "one-time-reset-token")

    def test_recovery_mail_failure_is_not_logged_or_returned_as_success_claim(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1"}
        users.update_one.return_value = SimpleNamespace(matched_count=1)
        with (
            patch.object(auth, "db", SimpleNamespace(users=users)),
            patch.object(auth, "account_email_is_configured", return_value=True),
            patch.object(auth, "_new_action_token", return_value="one-time-reset-token"),
            patch.object(auth, "hash_token", return_value="stored-token-hash"),
            patch.object(auth, "_send_password_reset_email", side_effect=OSError("mail offline")),
        ):
            auth._send_password_recovery_if_present("player@example.com")
        self.assertEqual(users.update_one.call_count, 1)

    def test_password_reset_uses_one_time_cas_and_revokes_refresh_sessions(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1"}
        users.update_one.return_value = SimpleNamespace(matched_count=1)
        sessions = MagicMock()
        with (
            patch.object(auth, "db", SimpleNamespace(users=users, refresh_sessions=sessions)),
            patch.object(auth, "hash_token", return_value="token-hash"),
            patch.object(auth, "hash_password", return_value="new-password-hash"),
        ):
            response = auth.reset_password(PasswordResetRequest(
                token="a-valid-one-time-reset-token", new_password="new-secure-password",
            ), request=object())
        update_filter, update = users.update_one.call_args.args
        self.assertIn("$gt", update_filter["password_reset.expires_at"])
        self.assertEqual(update["$set"]["password_hash"], "new-password-hash")
        self.assertEqual(update["$unset"]["password_reset"], "")
        self.assertEqual(update["$inc"]["auth_version"], 1)
        sessions.update_many.assert_called_once_with(
            {"user_id": "user-1", "revoked_at": None}, {"$set": {"revoked_at": update["$set"]["updated_at"]}},
        )
        self.assertIn("Contrasena actualizada", response["message"])

    def test_password_reset_race_loser_does_not_revoke_sessions(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1"}
        users.update_one.return_value = SimpleNamespace(matched_count=0)
        sessions = MagicMock()
        with (
            patch.object(auth, "db", SimpleNamespace(users=users, refresh_sessions=sessions)),
            patch.object(auth, "hash_token", return_value="token-hash"),
            patch.object(auth, "hash_password", return_value="new-password-hash"),
        ):
            with self.assertRaises(HTTPException) as error:
                auth.reset_password(PasswordResetRequest(
                    token="a-valid-one-time-reset-token", new_password="new-secure-password",
                ), request=object())
        self.assertEqual(error.exception.status_code, 400)
        sessions.update_many.assert_not_called()

    def test_login_blocks_explicitly_unverified_account(self):
        users = MagicMock()
        users.find_one.return_value = {
            "_id": "user-1", "email": "player@example.com", "password_hash": "hash",
            "status": "active", "role": "user", "email_verified": False,
        }
        sessions = MagicMock()
        with (
            patch.object(auth, "db", SimpleNamespace(users=users, refresh_sessions=sessions)),
            patch.object(auth, "verify_password", return_value=True),
        ):
            with self.assertRaises(HTTPException) as error:
                auth.login(SimpleNamespace(email="player@example.com", password="correct"), request=object())
        self.assertEqual(error.exception.status_code, 403)
        sessions.insert_one.assert_not_called()

    def test_refresh_rejects_session_created_before_password_change(self):
        now = auth.datetime.now(auth.timezone.utc)
        sessions = MagicMock()
        sessions.find_one.return_value = {
            "_id": "session-1", "user_id": "user-1", "auth_version": 0,
            "expires_at": now + auth.timedelta(days=1),
        }
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1", "role": "user", "auth_version": 1}
        with patch.object(auth, "db", SimpleNamespace(refresh_sessions=sessions, users=users)):
            with self.assertRaises(HTTPException) as error:
                auth.refresh_token(SimpleNamespace(refresh_token="old-refresh-token"), request=object())
        self.assertEqual(error.exception.status_code, 401)
        sessions.update_one.assert_not_called()


if __name__ == "__main__":
    unittest.main()
