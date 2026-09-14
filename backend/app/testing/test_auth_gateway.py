import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

import jwt
from fastapi import HTTPException

from app.api import auth, deps
from app.schemas import UserCreate
from app.services.identity_client import IdentityClientError


class AuthGatewayTests(unittest.TestCase):
    def test_registration_delegates_and_preserves_response(self):
        response = {"id": "user-1", "email": "user@example.com"}
        with patch.object(auth.IdentityClient, "register_user", return_value=response) as register:
            result = auth.register(db=MagicMock(), user_in=UserCreate(email="user@example.com", password="password"))

        self.assertEqual(result, response)
        register.assert_called_once_with("user@example.com", "password")

    def test_duplicate_registration_preserves_error(self):
        error = IdentityClientError(400, "The user with this email already exists in the system.")
        with patch.object(auth.IdentityClient, "register_user", side_effect=error):
            with self.assertRaisesRegex(HTTPException, "400") as context:
                auth.register(db=MagicMock(), user_in=UserCreate(email="user@example.com", password="password"))

        self.assertEqual(context.exception.status_code, 400)
        self.assertEqual(context.exception.detail, str(error))

    def test_login_delegates_and_preserves_token_response(self):
        response = {"access_token": "token", "token_type": "bearer"}
        form = MagicMock(username="user@example.com", password="password")
        with patch.object(auth.IdentityClient, "login", return_value=response) as login:
            result = auth.login_access_token(db=MagicMock(), form_data=form)

        self.assertEqual(result, response)
        login.assert_called_once_with("user@example.com", "password")

    def test_invalid_login_preserves_error(self):
        error = IdentityClientError(400, "Incorrect email or password")
        with patch.object(auth.IdentityClient, "login", side_effect=error):
            with self.assertRaises(HTTPException) as context:
                auth.login_access_token(db=MagicMock(), form_data=MagicMock(username="user@example.com", password="wrong"))

        self.assertEqual(context.exception.status_code, 400)
        self.assertEqual(context.exception.detail, "Incorrect email or password")

    @patch("app.api.deps.IdentityClient.get_user_by_id")
    @patch("app.api.deps.jwt.decode", return_value={"sub": "user-1"})
    def test_current_user_uses_identity_client_after_gateway_jwt_validation(self, decode, get_user):
        get_user.return_value = {
            "id": "user-1",
            "email": "user@example.com",
            "created_at": datetime.utcnow().isoformat(),
        }

        user = deps.get_current_user(token="token")

        self.assertEqual(user.id, "user-1")
        self.assertEqual(user.email, "user@example.com")
        decode.assert_called_once()
        get_user.assert_called_once_with("user-1")

    @patch("app.api.deps.jwt.decode", side_effect=jwt.InvalidTokenError("invalid"))
    def test_invalid_jwt_preserves_error(self, decode):
        with self.assertRaises(HTTPException) as context:
            deps.get_current_user(token="invalid")

        self.assertEqual(context.exception.status_code, 401)
        self.assertEqual(context.exception.detail, "Could not validate credentials")


if __name__ == "__main__":
    unittest.main()
