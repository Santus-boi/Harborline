from django.contrib import admin
from .models import Category, Asset

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'price', 'currency', 'status', 'is_featured')
    list_filter = ('category', 'status', 'is_featured')
    search_fields = ('title', 'location_city', 'location_country')