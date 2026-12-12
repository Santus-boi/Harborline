
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    CATEGORY_CHOICES = [
        ("RE", "Real Estate"),
        ("TR", "Truck"),
        ("CA", "Car"),
        ("AP", "Appliance"),
        ("EL", "Electronics"),
        ("SH", "Company Shares"),
        ("IN", "Business Inventory"),
        ("OA", "Other Assets"),
    ]

    name = models.CharField(max_length=50, choices=CATEGORY_CHOICES, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.get_name_display())
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_name_display()


class Asset(models.Model):
    STATUS_CHOICES = [
        ("SALE", "For Sale"),
        ("RENT", "For Rent"),
        ("SOLD", "Sold/Unavailable"),
    ]

    title = models.CharField(max_length=200)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="assets",
    )
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)

    currency = models.CharField(
        max_length=3,
        default="USD",
        choices=[
            ("USD", "USD"),
            ("EUR", "EUR"),
            ("GBP", "GBP"),
            ("NGN", "NGN"),
        ],
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="SALE",
    )

    location_city = models.CharField(max_length=100)
    location_country = models.CharField(max_length=100)

    bedrooms = models.PositiveIntegerField(null=True, blank=True)
    bathrooms = models.PositiveIntegerField(null=True, blank=True)
    square_feet = models.PositiveIntegerField(null=True, blank=True)

    brand = models.CharField(max_length=100, blank=True)
    model_name = models.CharField(max_length=100, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    condition = models.CharField(max_length=50, blank=True)
    quantity = models.PositiveIntegerField(null=True, blank=True)
    quantity_unit = models.CharField(max_length=30, blank=True)

    company_name = models.CharField(max_length=150, blank=True)
    stock_symbol = models.CharField(max_length=20, blank=True)
    stock_exchange = models.CharField(max_length=100, blank=True)

    main_image = models.ImageField(
        upload_to="assets/",
        blank=True,
        null=True,
    )

    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"


class AssetImage(models.Model):
    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="assets/gallery/")
    alt_text = models.CharField(max_length=200, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "created_at"]
        verbose_name = "Additional listing image"
        verbose_name_plural = "Additional listing images"

    def __str__(self):
        return f"Image for {self.asset.title}"
