 
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from .models import AccountProfile


class RegistrationForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    phone = forms.CharField(max_length=30)
    account_type = forms.ChoiceField(
        choices=AccountProfile.ACCOUNT_TYPES
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput,
        label="Password",
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirm password",
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("This username is already taken.")

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")

        return email

    def clean(self):
        cleaned_data = super().clean()

        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Passwords do not match.")

        return cleaned_data


class RoleLoginForm(AuthenticationForm):
    account_type = forms.ChoiceField(
        choices=AccountProfile.ACCOUNT_TYPES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
