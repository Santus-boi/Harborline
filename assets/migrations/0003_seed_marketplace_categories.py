
from django.db import migrations


def seed_categories(apps, schema_editor):
    Category = apps.get_model("assets", "Category")

    categories = [
        ("RE", "real-estate"),
        ("TR", "truck"),
        ("CA", "car"),
        ("AP", "appliance"),
        ("EL", "electronics"),
        ("SH", "company-shares"),
        ("IN", "business-inventory"),
        ("OA", "other-assets"),
    ]

    for code, slug in categories:
        category, created = Category.objects.get_or_create(
            name=code,
            defaults={"slug": slug},
        )

        if not category.slug:
            category.slug = slug
            category.save(update_fields=["slug"])


class Migration(migrations.Migration):

    dependencies = [
        ("assets", "0002_expand_marketplace_categories"),
    ]

    operations = [
        migrations.RunPython(
            seed_categories,
            migrations.RunPython.noop,
        ),
    ]
