from django.shortcuts import get_object_or_404, render, redirect
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.http import require_safe, require_http_methods
from django.core.cache import cache
from django.contrib import messages
from django.urls import reverse
from django.utils.cache import patch_cache_control
import json
from .models import Company, Product, Asset
from .forms import Wholesale, Contact
from .showcase import product_scene

pages = {
    "home": (
        "Confectionery manufacturer in Pakistan",
        "Discover candies and toffees made by Novella Foods in Pakistan. Explore the collection and enquire about wholesale distribution.",
    ),
    "products": (
        "Our products",
        "Explore Novella Foods candy and toffee packaging, flavours and wholesale options.",
    ),
    "about": (
        "About us",
        "Meet Novella Foods, a confectionery manufacturer based in Pakistan.",
    ),
    "manufacturing": (
        "Manufacturing",
        "Explore Novella Foods manufacturing, packaging and quality information.",
    ),
    "wholesale": (
        "Wholesale & distribution",
        "Send a distribution or wholesale enquiry to Novella Foods in Pakistan.",
    ),
    "contact": (
        "Contact us",
        "Get in touch with Novella Foods about our confectionery range.",
    ),
    "privacy": (
        "Privacy notice",
        "How Novella Foods handles enquiries and essential cookies.",
    ),
}


def page(request, template, **context):
    name = request.resolver_match.url_name
    item = context.get("item")
    title, description = (
        (
            item.name,
            item.description[:155]
            or f"Explore {item.name} by Novella Foods and request wholesale details.",
        )
        if item
        else pages[name]
    )
    canonical = settings.SITE_URL + request.path
    company = Company.objects.get(pk=1)
    schema = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Novella Foods",
        "url": settings.SITE_URL,
        "address": {"@type": "PostalAddress", "addressCountry": "PK"},
    }
    image = settings.SITE_URL + (
        item.cover.src if item and item.cover else "/static/logo.svg"
    )
    if item:
        schema = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": title,
            "description": description,
            "brand": {"@type": "Brand", "name": "Novella Foods"},
            "url": canonical,
        }
        if item.cover:
            schema["image"] = image
    return render(
        request,
        template + ".html",
        dict(
            context,
            company=company,
            nav=name,
            title=title,
            description=description,
            canonical=canonical,
            image=image,
            schema=json.dumps(schema).replace("<", "\\u003c"),
            categories=Product.objects.order_by("category")
            .values_list("category", flat=True)
            .distinct(),
        ),
    )


def products():
    return Product.objects.prefetch_related("photos")


@require_safe
def home(request):
    featured = list(products().filter(featured=True))
    return page(
        request,
        "home",
        items=featured,
        slides=[product_scene(p) for p in featured if p.cover],
    )


@require_safe
def collection(request):
    items = products()
    q = request.GET.get("q", "").strip()[:90]
    category = request.GET.get("category", "")[:45]
    if category:
        items = items.filter(category=category)
    if q:
        from django.db.models import Q

        items = items.filter(
            Q(name__icontains=q) | Q(flavours__icontains=q) | Q(category__icontains=q)
        )
    return page(request, "products", items=items, q=q, category=category)


@require_safe
def detail(request, slug):
    replacement = {"zombie": "monstix", "fruity-99": "fruitz-9999"}.get(slug)
    if (
        replacement
        and Product.objects.filter(slug=replacement).exists()
        and not Product.objects.filter(slug=slug).exists()
    ):
        return redirect("product", slug=replacement, permanent=True)
    item = get_object_or_404(products(), slug=slug)
    return page(
        request,
        "product",
        item=item,
        items=products().exclude(pk=item.pk)[:4],
        toffee_gallery=item.slug in {"eclair-delvor", "fruitz-9999"}
        and len(item.photos.all()) > 1,
    )


@require_safe
def information(request):
    factory = request.resolver_match.url_name == "manufacturing"
    return page(
        request,
        "info",
        factory=factory,
        sections=Company.objects.get(pk=1).sections(factory),
    )


@require_http_methods(["GET", "HEAD", "POST"])
def enquiry(request, trade=False):
    form_class = Wholesale if trade else Contact
    form = form_class(
        request.POST if request.method == "POST" else None,
        initial={
            "products": Product.objects.filter(
                slug=request.GET.get("product", "")
            ).values_list("id", flat=True)
        },
    )
    if request.method == "POST" and form.is_valid():
        key = "submission:" + form.cleaned_data["email"].lower().replace(" ", "")[:200]
        cache.add(key, 0, 600)
        if cache.incr(key) > 5:
            form.add_error(None, "Too many messages. Please try again in ten minutes.")
        else:
            form.save()
            messages.success(request, "Thank you! Your enquiry has been received.")
            return redirect(request.path)
    return page(request, "form", form=form, trade=trade)


@require_safe
def photo(request, key):
    asset = get_object_or_404(Asset, pk=key)
    response = HttpResponse(bytes(asset.content), content_type="image/webp")
    patch_cache_control(response, public=True, max_age=86400)
    return response


def sitemap(request):
    paths = [reverse(k) for k in pages] + [
        p.get_absolute_url() for p in Product.objects.all()
    ]
    return render(
        request,
        "map.xml",
        {"paths": paths, "base": settings.SITE_URL},
        content_type="application/xml",
    )


def robots(request):
    return HttpResponse(
        f"User-agent: *\nDisallow: /admin/\nSitemap: {settings.SITE_URL}/sitemap.xml\n",
        content_type="text/plain",
    )
