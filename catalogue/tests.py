import json, re, secrets
from pathlib import Path
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.cache import cache
from .models import Product, Enquiry, Asset
from .views import pages


class StoreTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_public(self):
        paths = re.findall(
            r"<loc>http://127.0.0.1:8000(.*?)</loc>",
            self.client.get("/sitemap.xml").content.decode(),
        )
        self.assertEqual(len(paths), len(pages) + 7)
        links = set()
        for path in paths:
            page = self.client.get(path)
            self.assertEqual(page.status_code, 200, path)
            html = page.content.decode()
            self.assertIn('<link rel="canonical"', html)
            json.loads(
                re.search('application/ld\\+json">(.*?)</script>', html).group(1)
            )
            links.update(re.findall('href="(/(?!static/)[^"]*)"', html))
        for link in links:
            self.assertEqual(self.client.get(link).status_code, 200, link)
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /admin/")
        for path in ["/missing/", "/products/missing/"]:
            self.assertContains(
                self.client.get(path), "Treat not found", status_code=404
            )
        self.assertContains(
            self.client.get("/products/?category=Toffees"), 'class="card"', count=2
        )
        self.assertContains(self.client.get("/products/?q=LOVE"), "Love Candy")
        self.assertContains(self.client.get("/products/?q=xyz"), "No products")

    def test_fruitz(self):
        item = Product.objects.get(slug="fruitz-9999")
        self.assertRedirects(
            self.client.get("/products/fruity-99/"),
            item.get_absolute_url(),
            status_code=301,
        )
        self.assertContains(self.client.get("/products/?q=fruitz"), "Fruitz 9999")
        self.assertEqual(item.category, "Toffees")
        self.assertEqual(item.flavours, "")
        self.assertEqual(item.cover.sample, "fruitz")
        self.assertEqual(
            [w.wrapper_colour for w in item.wrappers],
            ["Lavender", "Copper", "Light green", "Sky blue", "Pink", "Orange"],
        )
        home = self.client.get("/")
        for photo in item.photos.all():
            self.assertContains(home, photo.src)
            self.assertTrue(Path("assets/photos", photo.sample + ".webp").is_file())

    def test_enquiries(self):
        self.assertEqual(
            Client(enforce_csrf_checks=True).post("/contact/", {}).status_code, 403
        )
        data = {
            "full_name": "Sample Person",
            "email": "sample@example.org",
            "message": "Contact me",
        }
        for path in ["/contact/", "/wholesale/"]:
            self.assertContains(self.client.post(path, {}), "Please check")
            self.assertContains(
                self.client.post(path, {**data, "email": "bad"}), "Please check"
            )
        self.assertContains(
            self.client.post("/contact/", data, follow=True), "has been received"
        )
        data.update(
            business_name="Shop",
            city="City",
            phone="+923001234567",
            business_type="Distributor",
            products=[1, 2],
            estimated_order_quantity="5 cases",
            message="",
        )
        self.assertContains(
            self.client.post("/wholesale/", {**data, "products": [54]}), "Please check"
        )
        self.assertContains(
            self.client.post("/wholesale/", data, follow=True), "has been received"
        )
        self.assertEqual(Enquiry.objects.count(), 2)
        self.assertEqual(
            Enquiry.objects.get(trade=True).interests, "Mini Candy, Eclair Delvor"
        )

    def login(self):
        self.assertEqual(self.client.get("/admin/catalogue/enquiry/").status_code, 302)
        password = secrets.token_urlsafe(36)
        get_user_model().objects.create_superuser("owner", password=password)
        self.client.post("/admin/login/", {"username": "owner", "password": "wrong"})
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.post("/admin/login/", {"username": "owner", "password": password})
        self.assertContains(self.client.get("/admin/"), "Manage your website")

    def test_management(self):
        self.test_enquiries()
        self.login()
        self.assertContains(
            self.client.get("/admin/catalogue/enquiry/"), "Sample Person"
        )
        prefix = "/admin/catalogue/product/"
        data = {
            "name": "Test Product",
            "slug": "new-item",
            "category": "Test",
            "position": 3,
            "featured": "on",
            "photos-TOTAL_FORMS": 1,
            "photos-INITIAL_FORMS": 0,
            "photos-0-position": 0,
            "photos-0-alt": "New wrapper",
            "photos-0-image": SimpleUploadedFile(
                "sample.webp", Path("assets/photos/green.webp").read_bytes()
            ),
        }
        result = self.client.post(prefix + "add/", data)
        self.assertEqual(result.status_code, 302)
        item = Product.objects.get(slug="new-item")
        self.assertContains(self.client.get("/"), "Test Product")
        self.assertEqual(self.client.get(item.cover.src)["Content-Type"], "image/webp")
        data.pop("photos-0-image")
        data.update(
            {
                "photos-INITIAL_FORMS": 1,
                "photos-0-id": item.cover.pk,
                "photos-0-product": item.pk,
                "flavours": "Sample",
                "description": "Updated",
                "category": "New",
            }
        )
        self.assertEqual(
            self.client.post(prefix + str(item.pk) + "/change/", data).status_code, 302
        )
        self.assertContains(self.client.get(item.get_absolute_url()), "Updated")
        self.assertEqual(
            self.client.post(
                prefix + str(item.pk) + "/delete/", {"post": "yes"}
            ).status_code,
            302,
        )
        self.assertFalse(Product.objects.filter(pk=item.pk).exists())
        self.assertFalse(Asset.objects.exists())

    def test_company(self):
        self.login()
        result = self.client.post(
            "/admin/catalogue/company/1/change/",
            {
                "introduction": "New description",
                "history": "Example",
                "whatsapp": "+923001234567",
                "address": "Demo",
                "photos-TOTAL_FORMS": 0,
                "photos-INITIAL_FORMS": 0,
            },
        )
        self.assertEqual(result.status_code, 302)
        self.assertContains(self.client.get("/contact/"), "https://wa.me/923001234567")
        self.assertContains(self.client.get("/contact/"), "google.com/maps/search/")
        self.assertContains(self.client.get("/about/"), "Example")
