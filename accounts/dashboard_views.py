
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .models import AccountProfile


@login_required
def buyer_dashboard(request):
    profile = AccountProfile.objects.filter(
        user=request.user
    ).first()

    if profile is None or profile.account_type != "BUYER":
        messages.error(
            request,
            "You do not have permission to access the buyer dashboard.",
        )
        return redirect("home")

    return render(
        request,
        "accounts/buyer/dashboard.html",
        {
            "profile": profile,
            "display_name": (
                request.user.get_full_name()
                or request.user.username
            ),
        },
    )
