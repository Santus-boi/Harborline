
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("assets", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="category",
            name="name",
            field=models.CharField(
                choices=[
                    ("RE", "Real Estate"),
                    ("TR", "Truck"),
                    ("CA", "Car"),
                    ("AP", "Appliance"),
                    ("EL", "Electronics"),
                    ("SH", "Company Shares"),
                    ("IN", "Business Inventory"),
                    ("OA", "Other Assets"),
                ],
                max_length=50,
                unique=True,
            ),
        ),
        migrations.AlterField(
            model_name="asset",
            name="currency",
            field=models.CharField(
                choices=[
                    ("USD", "USD"),
                    ("EUR", "EUR"),
                    ("GBP", "GBP"),
                    ("NGN", "NGN"),
                ],
                default="USD",
                max_length=3,
            ),
        ),
        migrations.AddField(
            model_name="asset",
            name="brand",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name="asset",
            name="model_name",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name="asset",
            name="year",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="asset",
            name="condition",
            field=models.CharField(blank=True, max_length=50),
        ),
        migrations.AddField(
            model_name="asset",
            name="quantity",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="asset",
            name="quantity_unit",
            field=models.CharField(blank=True, max_length=30),
        ),
        migrations.AddField(
            model_name="asset",
            name="company_name",
            field=models.CharField(blank=True, max_length=150),
        ),
        migrations.AddField(
            model_name="asset",
            name="stock_symbol",
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name="asset",
            name="stock_exchange",
            field=models.CharField(blank=True, max_length=100),
        ),
    ]
