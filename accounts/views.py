
import logging

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.views.decorators.http import require_POST

from .forms import RegistrationForm, RoleLoginForm
from .models import AccountProfile


logger = logging.getLogger(__name__)


def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegistrationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data

        try:
            validate_password(data["password1"])
        except ValidationError as error:
            form.add_error("password1", error)

        if form.errors:
            return render(
                request,
                "accounts/register.html",
                {"form": form},
            )

        with transaction.atomic():
            user = User.objects.create_user(
                username=data["username"],
                email=data["email"],
                password=data["password1"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                is_active=False,
            )

            AccountProfile.objects.create(
                user=user,
                account_type=data["account_type"],
                phone=data["phone"],
            )

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        verification_url = request.build_absolute_uri(
            reverse(
                "verify_email",
                kwargs={
                    "uidb64": uid,
                    "token": token,
                },
            )
        )

        try:
            send_mail(
                subject="Verify your Harborline account",
                message=(
                    f"Hello {user.first_name},\n\n"
                    "Please verify your Harborline account "
                    "by opening this link:\n\n"
                    f"{verification_url}\n\n"
                    "If you did not create this account, "
                    "ignore this email."
                ),
                from_email=getattr(
                    settings,
                    "DEFAULT_FROM_EMAIL",
                    None,
                ),
                recipient_list=[user.email],
                fail_silently=False,
            )

        except Exception:
            logger.exception(
                "Harborline verification email failed for %s",
                user.email,
            )

            user.delete()

            messages.error(
                request,
                "We could not send your verification email. Please try again.",
            )

            return render(
                request,
                "accounts/register.html",
                {"form": form},
            )

        return render(
            request,
            "accounts/check_email.html",
            {"email": user.email},
        )

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )


def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)

    except (
        TypeError,
        ValueError,
        OverflowError,
        User.DoesNotExist,
    ):
        user = None

    if user is None:
        messages.error(
            request,
            "This verification link is invalid.",
        )
        return redirect("register")

    if user.is_active:
        messages.info(
            request,
            "Your email is already verified.",
        )
        return redirect("login")

    if default_token_generator.check_token(user, token):
        user.is_active = True
        user.save(update_fields=["is_active"])

        messages.success(
            request,
            "Your email has been verified. You can now log in.",
        )

        return redirect("login")

    messages.error(
        request,
        "This verification link is invalid or has expired.",
    )

    return redirect("register")


def user_login(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RoleLoginForm(
        request=request,
        data=request.POST or None,
    )

    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        selected_role = form.cleaned_data["account_type"]

        profile, created = AccountProfile.objects.get_or_create(
            user=user,
            defaults={"account_type": "BUYER"},
        )

        if profile.account_type != selected_role:
            messages.error(
                request,
                "The selected account type does not match this account.",
            )

            return render(
                request,
                "accounts/login.html",
                {"form": form},
            )

        login(request, user)

        messages.success(
            request,
            "Welcome back to Harborline.",
        )

        # Temporary destination until buyer and seller dashboards exist.
        return redirect("home")

    return render(
        request,
        "accounts/login.html",
        {"form": form},
    )


@require_POST
def user_logout(request):
    logout(request)

    messages.success(
        request,
        "You have been logged out.",
    )

    return redirect("home")
