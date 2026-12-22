from django.db import migrations, models


def feature_fruitz(apps, schema_editor):
    Product = apps.get_model("catalogue", "Product")
    Photo = apps.get_model("catalogue", "ProductPhoto")
    product = Product.objects.filter(slug="fruity-99").first()
    if not product or Product.objects.filter(slug="fruitz-9999").exists():
        return
    product.name = "Fruitz 9999"
    product.slug = "fruitz-9999"
    product.category = "Toffees"
    product.featured = True
    if not product.description:
        product.description = "Fruitz 9999 brings six colours together in a golden pouch. Each toffee comes in its own twist wrapper with silver and gold detailing."
    product.save()
    if Photo.objects.filter(product=product).exists():
        return  # Keep any photography already supplied by the owner.
    Photo.objects.create(
        product=product,
        sample="fruitz",
        alt="Fruitz 9999 gold pouch of individually wrapped toffees",
    )
    for position, (key, colour) in enumerate(
        [
            ("lavender", "Lavender"),
            ("copper", "Copper"),
            ("green", "Light green"),
            ("blue", "Sky blue"),
            ("pink", "Pink"),
            ("orange", "Orange"),
        ],
        start=1,
    ):
        Photo.objects.create(
            product=product,
            position=position,
            sample=f"fruitz-{key}",
            alt=f"Fruitz 9999 toffee in a {colour.lower()} wrapper",
            wrapper_colour=colour,
        )


class Migration(migrations.Migration):
    dependencies = [("catalogue", "0006_carousel")]
    operations = [
        migrations.AlterField(
            model_name="productphoto",
            name="wrapper_colour",
            field=models.CharField(
                blank=True,
                max_length=40,
                help_text="Set for individual wrappers only. Up to six float around this product on the homepage.",
            ),
        ),
        migrations.RunPython(feature_fruitz),
    ]
