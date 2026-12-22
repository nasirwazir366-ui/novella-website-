from django.contrib import admin
from django.urls import path
from catalogue import views as v

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", v.home, name="home"),
    path("products/", v.collection, name="products"),
    path("products/<slug:slug>/", v.detail, name="product"),
    path("about/", v.information, name="about"),
    path("manufacturing/", v.information, name="manufacturing"),
    path("wholesale/", v.enquiry, {"trade": True}, name="wholesale"),
    path("contact/", v.enquiry, name="contact"),
    path("privacy/", v.page, {"template": "privacy"}, name="privacy"),
    path("photos/<str:key>/", v.photo, name="photo"),
    path("sitemap.xml", v.sitemap),
    path("robots.txt", v.robots),
]
