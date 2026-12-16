import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from pydantic import ValidationError

from app.api.v1.auth import change_password
from app.schemas import ChangePasswordRequest


class PasswordChangeTests(unittest.TestCase):
    def test_change_password_verifies_old_password_and_revokes_refresh_sessions(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1", "password_hash": "old-hash"}
        users.update_one.return_value = SimpleNamespace(matched_count=1)
        sessions = MagicMock()
        data = ChangePasswordRequest(
            current_password="current-pass-1",
            new_password="new-password-123",
        )

        with (
            patch("app.api.v1.auth.db", SimpleNamespace(users=users, refresh_sessions=sessions)),
            patch("app.api.v1.auth.verify_password", side_effect=[True, False]),
            patch("app.api.v1.auth.hash_password", return_value="new-hash"),
            patch("app.api.v1.auth.enforce_rate_limit"),
        ):
            result = change_password(data, request=object(), user={"_id": "user-1"})

        self.assertIn("Contraseña actualizada", result["message"])
        self.assertEqual(users.update_one.call_args.args[1]["$set"]["password_hash"], "new-hash")
        self.assertEqual(users.update_one.call_args.args[1]["$inc"]["auth_version"], 1)
        sessions.update_many.assert_called_once()
        self.assertEqual(sessions.update_many.call_args.args[0], {"user_id": "user-1", "revoked_at": None})

    def test_change_password_rejects_an_incorrect_current_password(self):
        users = MagicMock()
        users.find_one.return_value = {"_id": "user-1", "password_hash": "old-hash"}

        with (
            patch("app.api.v1.auth.db", SimpleNamespace(users=users)),
            patch("app.api.v1.auth.verify_password", return_value=False),
            patch("app.api.v1.auth.enforce_rate_limit"),
        ):
            with self.assertRaises(HTTPException) as error:
                change_password(
                    ChangePasswordRequest(current_password="wrong", new_password="new-password-123"),
                    request=object(),
                    user={"_id": "user-1"},
                )

        self.assertEqual(error.exception.status_code, 400)
        users.update_one.assert_not_called()

    def test_change_password_requires_a_different_strong_password(self):
        with self.assertRaises(ValidationError):
            ChangePasswordRequest(current_password="same-password", new_password="same-password")
        with self.assertRaises(ValidationError):
            ChangePasswordRequest(current_password="current", new_password="short")


if __name__ == "__main__":
    unittest.main()
