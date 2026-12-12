
import json
import logging
import os
from email.utils import parseaddr
from html import escape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import (
    urlsafe_base64_encode,
    urlsafe_base64_decode,
)
from django.views.decorators.http import require_POST

from .forms import RegistrationForm, RoleLoginForm
from .models import AccountProfile


logger = logging.getLogger(__name__)


def send_brevo_email(recipient, subject, text_content, html_content):
    api_key = os.environ.get("BREVO_API_KEY")

    if not api_key:
        raise RuntimeError("BREVO_API_KEY is not configured.")

    sender_name, sender_email = parseaddr(
        settings.DEFAULT_FROM_EMAIL
    )

    if not sender_email:
        raise RuntimeError(
            "DEFAULT_FROM_EMAIL is not configured correctly."
        )

    payload = {
        "sender": {
            "name": sender_name or "Harborline",
            "email": sender_email,
        },
        "to": [
            {
                "email": recipient,
            }
        ],
        "subject": subject,
        "textContent": text_content,
        "htmlContent": html_content,
    }

    request = Request(
        url="https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=25) as response:
            result = response.read().decode("utf-8")
            return json.loads(result) if result else {}

    except HTTPError as error:
        error_body = error.read().decode(
            "utf-8",
            errors="replace",
        )

        logger.error(
            "Brevo API returned HTTP %s: %s",
            error.code,
            error_body,
        )

        raise RuntimeError(
            f"Brevo rejected the email request (HTTP {error.code})."
        ) from error

    except URLError as error:
        logger.error(
            "Could not connect to Brevo API: %s",
            error.reason,
        )
        raise RuntimeError(
            "Could not connect to Brevo email service."
        ) from error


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

        try:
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

                uid = urlsafe_base64_encode(
                    force_bytes(user.pk)
                )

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

                safe_name = escape(user.first_name)
                safe_url = escape(verification_url, quote=True)

                text_content = (
                    f"Hello {user.first_name},\n\n"
                    "Please verify your Harborline account "
                    "by opening this link:\n\n"
                    f"{verification_url}\n\n"
                    "If you did not create this account, "
                    "ignore this email."
                )

                html_content = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport"
                          content="width=device-width, initial-scale=1.0">
                    <title>Verify your Harborline account</title>
                </head>
                <body style="
                    margin: 0;
                    padding: 30px 15px;
                    background: #f4f6f9;
                    font-family: Arial, sans-serif;
                    color: #202938;
                ">
                    <div style="
                        max-width: 560px;
                        margin: 0 auto;
                        padding: 35px;
                        background: #ffffff;
                        border-radius: 12px;
                    ">
                        <h1 style="
                            margin-top: 0;
                            color: #172b4d;
                            font-size: 25px;
                        ">
                            Harborline
                        </h1>

                        <h2 style="font-size: 21px;">
                            Verify your email address
                        </h2>

                        <p>Hello {safe_name},</p>

                        <p>
                            Thank you for creating a Harborline account.
                            Confirm your email address by clicking below.
                        </p>

                        <p style="margin: 30px 0;">
                            <a href="{safe_url}" style="
                                display: inline-block;
                                padding: 14px 25px;
                                background: #172b4d;
                                color: #ffffff;
                                text-decoration: none;
                                border-radius: 6px;
                                font-weight: bold;
                            ">
                                Verify Email Address
                            </a>
                        </p>

                        <p style="font-size: 14px; color: #64748b;">
                            If the button does not work, copy and paste
                            this link into your browser:
                        </p>

                        <p style="
                            font-size: 13px;
                            overflow-wrap: anywhere;
                        ">
                            <a href="{safe_url}">
                                {safe_url}
                            </a>
                        </p>

                        <hr style="
                            border: 0;
                            border-top: 1px solid #e5e7eb;
                            margin: 25px 0;
                        ">

                        <p style="
                            font-size: 12px;
                            color: #64748b;
                        ">
                            If you did not create this account,
                            you can safely ignore this email.
                        </p>
                    </div>
                </body>
                </html>
                """

                send_brevo_email(
                    recipient=user.email,
                    subject="Verify your Harborline account",
                    text_content=text_content,
                    html_content=html_content,
                )

        except Exception:
            logger.exception(
                "Harborline registration or verification email "
                "failed for %s",
                data["email"],
            )

            messages.error(
                request,
                "We could not send your verification email. "
                "Please try again.",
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
