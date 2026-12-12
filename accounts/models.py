
from django.conf import settings
from django.db import models


class AccountProfile(models.Model):

    ACCOUNT_TYPES = [
        ("BUYER", "Buyer"),
        ("SELLER", "Seller"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_profile",
    )

    account_type = models.CharField(
        max_length=10,
        choices=ACCOUNT_TYPES,
        default="BUYER",
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_account_type_display()}"


class SavedListing(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_listings",
    )

    asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.CASCADE,
        related_name="saved_by_users",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "asset"],
                name="unique_user_saved_asset",
            )
        ]

    def __str__(self):
        return f"{self.user.username} saved {self.asset.title}"
