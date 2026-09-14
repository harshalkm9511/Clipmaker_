import json
import unittest
from unittest.mock import patch

from app.services.identity_client import IdentityClient


class IdentityClientTests(unittest.TestCase):
    @patch("app.services.identity_client.urlopen")
    def test_register_sends_internal_request(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps({"id": "user-1"}).encode()

        result = IdentityClient("http://identity:8005").register_user(
            "user@example.com", "password"
        )

        self.assertEqual(result, {"id": "user-1"})
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://identity:8005/internal/register")
        self.assertEqual(request.get_header("X-internal-caller"), "backend")
        self.assertEqual(
            json.loads(request.data),
            {"email": "user@example.com", "password": "password"},
        )

    @patch("app.services.identity_client.urlopen")
    def test_login_and_user_lookup_use_expected_endpoints(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.side_effect = [
            json.dumps({"access_token": "token", "token_type": "bearer"}).encode(),
            json.dumps({"id": "user-1", "email": "user@example.com"}).encode(),
        ]
        client = IdentityClient("http://identity:8005")

        self.assertEqual(client.login("user@example.com", "password")["access_token"], "token")
        self.assertEqual(client.get_user_by_id("user-1")["id"], "user-1")
        self.assertEqual(
            [call.args[0].full_url for call in urlopen.call_args_list],
            [
                "http://identity:8005/internal/login",
                "http://identity:8005/internal/users/user-1",
            ],
        )


if __name__ == "__main__":
    unittest.main()
