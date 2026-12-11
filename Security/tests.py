import re
from datetime import timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from django.conf import settings
from django.contrib.sessions.models import Session
from django.core import mail
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from allauth.mfa.totp.internal.auth import hotp_value, format_hotp_value
from Database.models import Challenge, Member


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", LOCAL_PREVIEW=True)
class VerificationTests(TestCase):
    def start(self):
        self.assertRedirects(self.client.post("/sign-in/preview/"), "/verify/")
        self.assertNotIn("_auth_user_id", self.client.session)
        return re.search(r"\b[0-9]{6}\b", mail.outbox[-1].body)[0]

    def test_profile_and_logout_all(self):
        code = self.start()
        self.assertRedirects(self.client.post("/verify/", {"code": code}), "/account/")
        self.assertContains(self.client.get("/account/"), "Complete your profile")
        self.client.post("/account/", {"display_name": "Ada", "registration": "REG01"})
        self.assertContains(self.client.get("/account/"), "being reviewed")
        other = Client()
        second = Session.objects.get(session_key=self.client.session.session_key)
        second.session_key = "a" * 32
        second.save(force_insert=True)
        other.cookies[settings.SESSION_COOKIE_NAME] = second.session_key
        self.client.post("/sign-out/", {"all": "1"})
        self.assertRedirects(other.get("/account/"), "/sign-in/")
        self.assertRedirects(other.post("/verify/", {"code": code}), "/sign-in/")

    def test_expiry_resend_and_consumption(self):
        first = self.start()
        row = Challenge.objects.get()
        initial_digest = row.digest
        self.client.post("/verify/", {"action": "resend"})
        self.assertEqual(len(mail.outbox), 1)
        Challenge.objects.update(sent_at=timezone.now()-timedelta(minutes=11))
        self.assertContains(self.client.post("/verify/", {"code": first}), "no longer valid")
        self.client.post("/verify/", {"action": "resend"})
        self.assertEqual(len(mail.outbox), 2)
        row.refresh_from_db()
        self.assertNotEqual(initial_digest, row.digest)
        code = re.search(r"\b[0-9]{6}\b", mail.outbox[-1].body)[0]
        self.client.post("/verify/", {"code": code})
        self.assertEqual(Challenge.objects.get().digest, "")

    def test_five_failures_lock_across_restarts(self):
        code = self.start()
        for _ in range(5):
            result = self.client.post("/verify/", {"code": "invalid"})
        self.assertContains(result, "15 minutes")
        self.assertContains(self.client.post("/verify/", {"code": code}), "15 minutes")
        self.client = Client()
        self.client.post("/sign-in/preview/")
        self.assertContains(self.client.get("/verify/"), "15 minutes")
        self.assertEqual(len(mail.outbox), 1)
        self.assertGreater(Challenge.objects.get().locked_until, timezone.now() + timedelta(minutes=14))

    def test_protected_pages_and_public_catalog(self):
        for path in ["/", "/support/", "/sign-in/", "/policies/privacy/", "/pricing/5/"]:
            self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.client.get("/accounts/password/reset/").status_code, 404)
        self.assertEqual(self.client.post("/sign-in/preview/", REMOTE_ADDR="192.0.2.2").status_code, 404)
        self.assertRedirects(self.client.get("/admin/"), "/admin/login/?next=/admin/")
        self.assertEqual(Client(enforce_csrf_checks=True).post("/sign-in/preview/").status_code, 403)
        with override_settings(LOCAL_PREVIEW=False):
            self.assertEqual(self.client.post("/sign-in/preview/").status_code, 404)


@override_settings(GOOGLE_ENABLED=True, LOCAL_PREVIEW=False, ADMIN_EMAILS={"admin@example.com"},
                   SOCIALACCOUNT_PROVIDERS={"google": {"APP": {"client_id": "test", "secret": "test", "key": ""}}},
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class GoogleFlowTests(TestCase):
    def google(self, email):
        response = self.client.post("/accounts/google/login/")
        state = parse_qs(urlparse(response.url).query)["state"][0]
        provider = "allauth.socialaccount.providers.google.views.GoogleOAuth2Adapter."
        identity = {"id": "google-123", "email": email, "verified_email": True, "given_name": "Ada"}
        with patch(provider+"get_access_token_data", return_value={"access_token": "fake"}), patch(provider+"_fetch_user_info", return_value=identity):
            return self.client.get("/accounts/google/login/callback/", {"state": state, "code": "test"})

    def email_code(self):
        return re.search(r"\b[0-9]{6}\b", next(m for m in reversed(mail.outbox) if "sign-in code" in m.subject).body)[0]

    def test_google_callback_requires_code_and_remembers_browser(self):
        self.assertRedirects(self.google("ada@example.com"), "/verify/")
        response = self.client.post("/verify/", {"code": self.email_code(), "remember": "on"})
        self.assertRedirects(response, "/account/")
        cookie = response.cookies["bm_device"].value
        self.client = Client()
        self.client.cookies["bm_device"] = cookie
        self.assertRedirects(self.google("ada@example.com"), "/account/")
        self.assertEqual(Member.objects.count(), 1)
        self.client = Client()
        Challenge.objects.update(sent_at=timezone.now()-timedelta(minutes=2))
        self.assertRedirects(self.google("ada@example.com"), "/verify/")

    def test_staff_enrollment_precedes_admin_access(self):
        self.assertRedirects(self.google("admin@example.com"), "/verify/")
        self.assertRedirects(self.client.post("/verify/", {"code": self.email_code()}), "/verify/authenticator/")
        data = self.client.get("/verify/authenticator/").context
        code = format_hotp_value(hotp_value(data["setup_key"], int(timezone.now().timestamp())//30))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post("/verify/authenticator/", {"code": code}), "/account/")
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        self.client.post("/sign-out/")
        Challenge.objects.update(sent_at=timezone.now()-timedelta(minutes=2))
        self.google("admin@example.com")
        self.client.post("/verify/", {"code": self.email_code()})
        self.assertFalse(self.client.get("/verify/authenticator/").context["setup_key"])
        self.assertContains(self.client.post("/verify/authenticator/", {"code": code}), "Incorrect code")
