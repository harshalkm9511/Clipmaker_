import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


SERVICE_ROOT = Path(__file__).resolve().parents[2] / "services" / "identity"
sys.path.insert(0, str(SERVICE_ROOT))

from identity.main import app, require_internal_caller
from identity.service import IdentityApplication


class IdentityServiceTests(unittest.TestCase):
    def test_internal_routes_and_identity(self):
        paths = {route.path for route in app.routes}
        self.assertIn("/internal/register", paths)
        self.assertIn("/internal/login", paths)
        self.assertIn("/internal/users/{user_id}", paths)
        with self.assertRaisesRegex(Exception, "Missing internal caller identity"):
            require_internal_caller(None)
        self.assertEqual(require_internal_caller("backend"), "backend")

    @patch("identity.service.security.get_password_hash", return_value="hashed")
    def test_registration_delegates_hashing_and_persists(self, hash_password):
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = None
        user = MagicMock(id="user-1", email="user@example.com")
        db.refresh.side_effect = lambda value: None

        with patch("identity.service.User", return_value=user) as user_model:
            result = IdentityApplication(db).register_user("user@example.com", "password")

        self.assertEqual(result, user)
        hash_password.assert_called_once_with("password")
        user_model.assert_called_once_with(email="user@example.com", hashed_password="hashed")
        db.commit.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
