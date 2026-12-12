
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("assets", "0003_seed_marketplace_categories"),
    ]

    operations = [
        migrations.CreateModel(
            name="AssetImage",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "image",
                    models.ImageField(upload_to="assets/gallery/"),
                ),
                (
                    "alt_text",
                    models.CharField(blank=True, max_length=200),
                ),
                (
                    "sort_order",
                    models.PositiveIntegerField(default=0),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    "asset",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="images",
                        to="assets.asset",
                    ),
                ),
            ],
            options={
                "verbose_name": "Additional listing image",
                "verbose_name_plural": "Additional listing images",
                "ordering": ["sort_order", "created_at"],
            },
        ),
    ]
