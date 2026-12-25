from django.shortcuts import render

from .forms import ProductFilterForm
from .models import Product


def product_list(request):
    """List products, narrowed by whichever filters the user filled in."""
    form = ProductFilterForm(request.GET)
    # Load categories and tags up front, so the page does not query per product.
    products = Product.objects.select_related("category").prefetch_related("tags")

    if form.is_valid():
        search = form.cleaned_data["q"]
        category = form.cleaned_data["category"]
        tags = form.cleaned_data["tags"]

        # One filter per word, so "copper cable" finds both words in any order.
        for word in search.split():
            products = products.filter(description__icontains=word)
        if category:
            products = products.filter(category=category)
        if tags and form.cleaned_data["match"] == "all":
            # One filter per tag, so a product must have every chosen tag to stay.
            for tag in tags:
                products = products.filter(tags=tag)
        elif tags:
            # A product matching two chosen tags would appear twice without distinct().
            products = products.filter(tags__in=tags).distinct()
    else:
        # For example, a category id in the URL that does not exist.
        products = products.none()

    return render(
        request, "catalog/product_list.html", {"form": form, "products": products}
    )
