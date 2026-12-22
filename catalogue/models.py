from uuid import uuid4
from io import BytesIO
from PIL import Image, ImageOps
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
from django.urls import reverse


# Keep optimized photos in a separate table so a Postgres backup includes media.
class Asset(models.Model):
    key = models.CharField(primary_key=True, max_length=48)
    content = models.BinaryField()


@deconstructible
class PhotoStorage(Storage):
    def exists(self, name):
        return Asset.objects.filter(pk=name).exists()

    def _save(self, name, content):
        key = uuid4().hex + ".webp"
        Asset.objects.create(key=key, content=content.read())
        return key

    def _open(self, name, mode="rb"):
        return ContentFile(bytes(Asset.objects.get(pk=name).content), name=name)

    def url(self, name):
        return reverse("photo", args=[name])


class Photo(models.Model):
    image = models.ImageField(
        storage=PhotoStorage(),
        blank=True,
        help_text="JPEG, PNG or WebP, up to 8 MB and 24 megapixels. Upload replaces the example.",
    )
    alt = models.CharField(max_length=150, verbose_name="Image description")
    sample = models.CharField(max_length=32, blank=True, editable=False)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["position", "pk"]

    @property
    def src(self):
        return self.image.url if self.image else f"/static/photos/{self.sample}.webp"

    def clean(self):
        if not self.image and not self.sample:
            raise ValidationError({"image": "Choose a photograph."})
        if self.image and not self.image._committed:
            try:
                with Image.open(self.image) as im:
                    if (
                        im.format not in ["JPEG", "PNG", "WEBP"]
                        or im.width * im.height > 24000000
                        or self.image.size > 8388608
                    ):
                        raise ValueError
                    im.thumbnail((1440, 1440))
                    buf = BytesIO()
                    ImageOps.exif_transpose(im).convert("RGBA").save(
                        buf, "WEBP", quality=85
                    )
                    self.image = ContentFile(buf.getvalue(), name="image.webp")
                    self.sample = ""
            except (ValueError, OSError, Image.DecompressionBombError):
                raise ValidationError({"image": "Invalid or oversized photo."})

    def __str__(self):
        return self.alt


class Product(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True, max_length=100)
    category = models.CharField(max_length=45)
    description = models.TextField(blank=True, max_length=1600)
    flavours = models.CharField(blank=True, max_length=300)
    specifications = models.TextField(blank=True, max_length=1600)
    packaging_sizes = models.CharField(max_length=250, blank=True)
    featured = models.BooleanField(default=False)
    position = models.PositiveSmallIntegerField(
        default=0,
        help_text="Lower numbers appear first. First three featured products with images form the homepage slideshow.",
    )

    class Meta:
        ordering = ["position", "name"]

    def get_absolute_url(self):
        return reverse("product", args=[self.slug])

    def __str__(self):
        return self.name

    @property
    def cover(self):
        return next(iter(self.photos.all()), None)


    @property
    def wrappers(self):
        return [photo for photo in self.photos.all() if photo.wrapper_colour]


class ProductPhoto(Photo):
    wrapper_colour = models.CharField(max_length=40, blank=True, help_text="Set for individual wrappers only. First five float around this product on the homepage.")
    product = models.ForeignKey(
        Product, related_name="photos", on_delete=models.CASCADE
    )


phone_validator = RegexValidator(
    r"^\+?[0-9][0-9 ()-]{5,22}[0-9]$",
    "Use a phone number including the area or country code.",
)


class Company(models.Model):
    introduction = models.TextField(
        default="Novella Foods makes candies and toffees in Pakistan. Explore our range for your shop, supermarket or distribution business."
    )
    history = models.TextField(blank=True)
    mission = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    manufacturing_journey = models.TextField(blank=True)
    business_values = models.TextField(blank=True)
    commitment_to_quality = models.TextField(blank=True)
    factory = models.TextField(blank=True)
    production_processes = models.TextField(blank=True)
    machinery = models.TextField(blank=True)
    packaging_operations = models.TextField(blank=True)
    quality_control = models.TextField(blank=True)
    whatsapp = models.CharField(
        blank=True,
        max_length=16,
        validators=[
            RegexValidator(r"^\+?[1-9]\d{7,14}$", "Include country code, digits only.")
        ],
    )
    phone = models.CharField(blank=True, max_length=24, validators=[phone_validator])
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=350, blank=True)
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)

    class Meta:
        verbose_name_plural = "Company & contact information"

    def __str__(self):
        return "Novella Foods"

    @property
    def wa(self):
        return self.whatsapp.lstrip("+")

    def sections(self, factory=False):
        fields = (
            "factory production_processes machinery packaging_operations quality_control"
            if factory
            else "history mission vision manufacturing_journey business_values commitment_to_quality"
        )
        return [
            (k.replace("_", " ").capitalize(), getattr(self, k)) for k in fields.split()
        ]


class FactoryPhoto(Photo):
    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="photos"
    )


class Enquiry(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    trade = models.BooleanField(default=False)
    full_name = models.CharField(max_length=100)
    business_name = models.CharField(max_length=150, blank=True)
    city = models.CharField(max_length=90, blank=True)
    phone = models.CharField(max_length=24, validators=[phone_validator], blank=True)
    email = models.EmailField()
    business_type = models.CharField(
        max_length=50,
        blank=True,
        choices=[
            (v, v)
            for v in [
                "Distributor",
                "Wholesaler",
                "Retailer",
                "Supermarket",
                "General store",
                "International buyer",
                "Other",
            ]
        ],
    )
    interests = models.TextField(blank=True)
    estimated_order_quantity = models.CharField(max_length=90, blank=True)
    message = models.TextField(max_length=2400, blank=True)
    reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created"]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(full_name="")
                & ~models.Q(email="")
                & (models.Q(trade=True) | ~models.Q(message="")),
                name="required_enquiry_fields",
            )
        ]

    def __str__(self):
        return self.full_name
