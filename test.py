import unittest

from werkzeug.security import check_password_hash

import main


class FakeDatabase:
    def __init__(self):
        self.users = {}

    def insert_users(self, email, password):
        self.users[email] = {"email": email, "password": password}

    def select_users(self, email):
        return self.users.get(email)


class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        self.database = FakeDatabase()
        main.db = self.database
        self.client = main.app.test_client()

    def tearDown(self):
        main.db = None

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Добро пожаловать".encode(), response.data)

    def test_register_and_login(self):
        response = self.client.post(
            "/register",
            data={"reg_email": "student@example.com", "reg_pass": "test-password"},
        )
        self.assertEqual(response.status_code, 200)
        stored = self.database.select_users("student@example.com")["password"]
        self.assertTrue(check_password_hash(stored, "test-password"))

        response = self.client.post(
            "/login",
            data={"log_name": "student@example.com", "log_pass": "test-password"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Вы вошли как".encode(), response.data)

    def test_login_rejects_wrong_password(self):
        self.database.insert_users("student@example.com", "correct-password")
        response = self.client.post(
            "/login",
            data={"log_name": "student@example.com", "log_pass": "wrong-password"},
        )
        self.assertIn("Неверная почта или пароль".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
