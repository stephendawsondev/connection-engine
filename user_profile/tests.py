from django.core.cache import cache
from django.test import TestCase
from django.contrib.auth.models import User


class CustomSignupTest(TestCase):
    def test_signup_women_in_tech(self):
        response = self.client.post(
            "/accounts/signup/",
            {
                "username": "testwit",
                "email": "testwit@test.com",
                "password1": "testpass123",
                "password2": "testpass123",
                "user_type": "wit",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="testwit")
        self.assertTrue(hasattr(user, "women_in_tech_profile"))

    def test_signup_os_maintainer(self):
        response = self.client.post(
            "/accounts/signup/",
            {
                "username": "testosm",
                "email": "testosm@test.com",
                "password1": "testpass123",
                "password2": "testpass123",
                "user_type": "osm",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="testosm")
        self.assertTrue(hasattr(user, "os_maintainer_profile"))

    def test_signup_mentor(self):
        response = self.client.post(
            "/accounts/signup/",
            {
                "username": "testmentor",
                "email": "testmentor@test.com",
                "password1": "testpass123",
                "password2": "testpass123",
                "user_type": "mentor",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="testmentor")
        self.assertTrue(hasattr(user, "mentor_profile"))


class SignInTest(TestCase):
    def setUp(self):
        # allauth counts sign-in attempts in the cache
        cache.clear()
        User.objects.create_user("alice", "alice@example.com", "testpass123")

    def log_in(self, login, password="testpass123", **extra):
        return self.client.post(
            "/accounts/login/", {"login": login, "password": password}, **extra
        )

    def signed_in(self):
        return "_auth_user_id" in self.client.session

    def test_log_in_with_username_or_email_then_log_out(self):
        for login in ("alice", "alice@example.com", "Alice@Example.com"):
            with self.subTest(login):
                self.assertEqual(self.log_in(login).status_code, 302)
                self.assertTrue(self.signed_in())
                self.client.get("/accounts/logout/")
                self.assertFalse(self.signed_in())

    def test_wrong_password_shows_an_error(self):
        response = self.log_in("alice", "wrong")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(self.signed_in())

    def test_one_visitors_failures_do_not_lock_out_another(self):
        for attempt in range(12):
            self.log_in(
                f"nobody{attempt}", "wrong", HTTP_X_FORWARDED_FOR="203.0.113.5"
            )
        self.log_in("alice", HTTP_X_FORWARDED_FOR="198.51.100.7")
        self.assertTrue(self.signed_in())

    def test_a_forged_forwarded_address_does_not_avoid_the_limit(self):
        for attempt in range(12):
            self.log_in(
                f"nobody{attempt}",
                "wrong",
                HTTP_X_FORWARDED_FOR=f"192.0.2.{attempt}, 203.0.113.5",
            )
        self.log_in("alice", HTTP_X_FORWARDED_FOR="192.0.2.99, 203.0.113.5")
        self.assertFalse(self.signed_in())
