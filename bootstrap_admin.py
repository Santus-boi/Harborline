
import os
import django

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "harborline_core.settings",
)

django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Never create duplicate administrator accounts.
if User.objects.filter(is_superuser=True).exists():
    print("Harborline administrator already exists. Skipping.")
else:
    username = os.environ.get("HARBORLINE_ADMIN_USERNAME")
    email = os.environ.get("HARBORLINE_ADMIN_EMAIL")
    password = os.environ.get("HARBORLINE_ADMIN_PASSWORD")

    if not any([username, email, password]):
        print("Admin bootstrap credentials not configured. Skipping.")
    elif not all([username, email, password]):
        raise RuntimeError("All three admin environment variables are required.")
    elif User.objects.filter(username=username).exists():
        raise RuntimeError("This username already exists but is not a superuser.")
    else:
        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
        )
        print("Harborline administrator created successfully.")
