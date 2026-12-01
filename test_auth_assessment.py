import importlib.util
import os
import sys
import unittest
import uuid
from pathlib import Path

from werkzeug.security import check_password_hash

# Test-only secret for local automated testing.
os.environ.setdefault(
    "FLASK_SECRET_KEY",
    "authentication-test-only-secret"
)

from app import app as remediated_app
from app import users as remediated_users


ROOT = Path(__file__).resolve().parent


def load_vulnerable_app():
    path = ROOT / "vulnerable-demo" / "app.py"

    spec = importlib.util.spec_from_file_location(
        "vulnerable_auth_app", path
    )

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    return module.app, module.users


vulnerable_app, vulnerable_users = load_vulnerable_app()


class AuthenticationAssessmentTests(unittest.TestCase):

    def setUp(self):
        self.vulnerable = vulnerable_app.test_client()
        self.remediated = remediated_app.test_client()

    def test_vulnerable_plaintext_password_storage(self):
        self.assertEqual(
            vulnerable_users["alice"]["password"],
            "alice123"
        )

    def test_vulnerable_hardcoded_secret(self):
        self.assertEqual(
            vulnerable_app.config["SECRET_KEY"],
            "insecure-training-secret"
        )

    def test_vulnerable_username_enumeration(self):
        unknown = self.vulnerable.post(
            "/api/login",
            json={"username": "unknown", "password": "wrong"}
        )

        incorrect = self.vulnerable.post(
            "/api/login",
            json={"username": "alice", "password": "wrong"}
        )

        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(incorrect.status_code, 401)

        self.assertNotEqual(
            unknown.json["error"],
            incorrect.json["error"]
        )

    def test_vulnerable_login_has_no_rate_limit(self):
        results = []

        for _ in range(7):
            response = self.vulnerable.post(
                "/api/login",
                json={"username": "alice", "password": "wrong"}
            )
            results.append(response.status_code)

        self.assertEqual(results, [401] * 7)

    def test_remediated_password_hashing_and_secret(self):
        stored_password = remediated_users["alice"]["password"]

        self.assertNotEqual(stored_password, "alice123")
        self.assertTrue(
            check_password_hash(stored_password, "alice123")
        )

        self.assertEqual(
            remediated_app.config["SECRET_KEY"],
            os.environ["FLASK_SECRET_KEY"]
        )

    def test_remediated_login_prevents_username_enumeration(self):
        unknown = self.remediated.post(
            "/api/login",
            json={"username": "unknown", "password": "wrong"}
        )

        incorrect = self.remediated.post(
            "/api/login",
            json={"username": "alice", "password": "wrong"}
        )

        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(incorrect.status_code, 401)
        self.assertEqual(unknown.json, incorrect.json)

    def test_remediated_login_rate_limiting(self):
        test_ip = str(uuid.uuid4())
        results = []

        for _ in range(6):
            response = self.remediated.post(
                "/api/login",
                json={"username": "alice", "password": "wrong"},
                environ_base={"REMOTE_ADDR": test_ip}
            )
            results.append(response.status_code)

        self.assertEqual(results[:5], [401] * 5)
        self.assertEqual(results[5], 429)

    def test_remediated_session_cookie_configuration(self):
        self.assertTrue(
            remediated_app.config["SESSION_COOKIE_HTTPONLY"]
        )

        self.assertEqual(
            remediated_app.config["SESSION_COOKIE_SAMESITE"],
            "Lax"
        )

        self.assertEqual(
            remediated_app.config["PERMANENT_SESSION_LIFETIME"].total_seconds(),
            1800
        )

        # Secure is disabled for the local HTTP training environment.
        self.assertFalse(
            remediated_app.config["SESSION_COOKIE_SECURE"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
