from django.conf import settings
from django.db import models


class Member(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    registration = models.CharField("registration number", max_length=40, blank=True)
    display_name = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=10, choices=[(s, s.title()) for s in ("pending", "approved", "rejected")], default="pending")
    worker = models.BooleanField(default=False)
    session_version = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.user.email


class Challenge(models.Model):
    member = models.OneToOneField(Member, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64, blank=True)
    nonce = models.CharField(max_length=64, blank=True)
    sent_at = models.DateTimeField(null=True)
    failures = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True)
    totp_counter = models.BigIntegerField(default=-1)


class Tier(models.Model):
    position = models.PositiveSmallIntegerField(unique=True)
    title = models.CharField(max_length=40)
    coverage = models.CharField(max_length=80)
    price = models.PositiveIntegerField()

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.title


class Ticket(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100)
    message = models.TextField(max_length=2000)
    created = models.DateTimeField(auto_now_add=True)
    reply = models.TextField(blank=True)

    def __str__(self):
        return self.subject
