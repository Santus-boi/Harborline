
from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Prefetch

from .models import Asset, AssetImage, Category


def home(request):
    categories = Category.objects.all().order_by("name")

    featured_assets = (
        Asset.objects
        .filter(is_featured=True)
        .exclude(status="SOLD")
        .select_related("category")
        .order_by("-created_at")[:6]
    )

    return render(
        request,
        "home.html",
        {
            "categories": categories,
            "featured_assets": featured_assets,
        },
    )


def category_list(request, slug):
    category = get_object_or_404(Category, slug=slug)

    assets = (
        Asset.objects
        .filter(category=category)
        .exclude(status="SOLD")
        .select_related("category")
        .order_by("-created_at")
    )

    search_query = request.GET.get("q", "").strip()

    if search_query:
        assets = assets.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(location_city__icontains=search_query)
            | Q(location_country__icontains=search_query)
            | Q(brand__icontains=search_query)
            | Q(model_name__icontains=search_query)
            | Q(company_name__icontains=search_query)
            | Q(stock_symbol__icontains=search_query)
        )

    return render(
        request,
        "category.html",
        {
            "category": category,
            "assets": assets,
            "search_query": search_query,
        },
    )


def asset_detail(request, pk):
    valid_gallery_images = (
        AssetImage.objects
        .filter(image__isnull=False)
        .exclude(image__exact="")
        .order_by("sort_order", "created_at")
    )

    asset = get_object_or_404(
        Asset.objects
        .select_related("category")
        .prefetch_related(
            Prefetch(
                "images",
                queryset=valid_gallery_images,
            )
        ),
        pk=pk,
    )

    gallery_images = [
        image
        for image in asset.images.all()
        if image.image and image.image.name
    ]

    return render(
        request,
        "asset_detail.html",
        {
            "asset": asset,
            "gallery_images": gallery_images,
        },
    )
