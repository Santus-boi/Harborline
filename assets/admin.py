
from django.contrib import admin
from .models import Category, Asset, AssetImage


class AssetImageInline(admin.TabularInline):
    model = AssetImage
    extra = 3
    fields = ("image", "alt_text", "sort_order")
    ordering = ("sort_order",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "price",
        "currency",
        "status",
        "location_country",
        "is_featured",
        "created_at",
    )

    list_filter = (
        "category",
        "status",
        "currency",
        "condition",
        "is_featured",
    )

    search_fields = (
        "title",
        "description",
        "brand",
        "model_name",
        "company_name",
        "stock_symbol",
        "location_city",
        "location_country",
    )

    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
    list_per_page = 25

    inlines = [AssetImageInline]

    fieldsets = (
        (
            "Listing Information",
            {
                "fields": (
                    "title",
                    "category",
                    "description",
                    "price",
                    "currency",
                    "status",
                )
            },
        ),
        (
            "Location",
            {
                "fields": ("location_city", "location_country")
            },
        ),
        (
            "Property Details",
            {
                "classes": ("collapse",),
                "fields": ("bedrooms", "bathrooms", "square_feet"),
            },
        ),
        (
            "Product and Inventory Details",
            {
                "classes": ("collapse",),
                "fields": (
                    "brand",
                    "model_name",
                    "year",
                    "condition",
                    "quantity",
                    "quantity_unit",
                ),
            },
        ),
        (
            "Company Share Reference",
            {
                "classes": ("collapse",),
                "fields": (
                    "company_name",
                    "stock_symbol",
                    "stock_exchange",
                ),
            },
        ),
        (
            "Media and Publishing",
            {
                "fields": (
                    "main_image",
                    "is_featured",
                    "created_at",
                )
            },
        ),
    )
