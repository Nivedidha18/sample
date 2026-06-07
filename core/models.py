from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    PLAN_STANDARD = "standard"
    PLAN_PROFESSIONAL = "professional"
    PLAN_ENTERPRISE = "enterprise"

    PLAN_CHOICES = [
        (PLAN_STANDARD, "Standard"),
        (PLAN_PROFESSIONAL, "Professional"),
        (PLAN_ENTERPRISE, "Enterprise"),
    ]

    user = models.OneToOneField(
        on_delete=models.CASCADE,
        related_name="profile",
        to=settings.AUTH_USER_MODEL,
    )
    plan = models.CharField(
        max_length=32,
        choices=PLAN_CHOICES,
        default=PLAN_STANDARD,
        help_text="IT subscription tier — controls which simulation modules are enabled.",
    )

    def __str__(self) -> str:
        return f"{self.user_id} - {self.plan}"

