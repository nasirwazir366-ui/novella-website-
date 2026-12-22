from django.contrib import admin
from django.utils.html import format_html
from .models import Product, Company, Enquiry, ProductPhoto, FactoryPhoto

admin.site.site_header = "Novella Foods"
admin.site.site_title = "Novella administration"
admin.site.index_title = "Manage your website"


class Gallery(admin.StackedInline):
    extra = 0
    readonly_fields = ["preview"]

    def preview(self, obj):
        if obj.pk:
            return format_html('<img src="{}" height="100" alt="{}">', obj.src, obj.alt)


class Packs(Gallery):
    model = ProductPhoto


class Factory(Gallery):
    model = FactoryPhoto


@admin.register(Product)
class Products(admin.ModelAdmin):
    inlines = [Packs]
    list_display = ["name", "category", "position", "featured"]
    list_editable = ["position", "featured"]
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ["category", "featured"]
    search_fields = ["name"]


@admin.register(Company)
class Business(admin.ModelAdmin):
    inlines = [Factory]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Enquiry)
class Inbox(admin.ModelAdmin):
    list_display = [
        "full_name",
        "business_name",
        "email",
        "trade",
        "created",
        "reviewed",
    ]
    list_editable = ["reviewed"]
    search_fields = ["full_name", "business_name", "email", "interests"]
    list_filter = ["reviewed", "trade"]
    readonly_fields = [f.name for f in Enquiry._meta.fields if f.name != "reviewed"]

    def has_add_permission(self, request):
        return False
