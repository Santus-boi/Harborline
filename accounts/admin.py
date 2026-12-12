
from django.contrib import admin
from .models import AccountProfile


@admin.register(AccountProfile)
class AccountProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "account_type",
        "phone",
        "created_at",
    )

    list_filter = (
        "account_type",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "phone",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )
