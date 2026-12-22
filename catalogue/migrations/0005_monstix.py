from django.db import migrations


def rename(apps, schema_editor):
    Product = apps.get_model("catalogue", "Product")
    Photo = apps.get_model("catalogue", "ProductPhoto")
    product = Product.objects.filter(slug="zombie").first()
    if not product:
        return
    product.name = "Monstix"
    product.slug = "monstix"
    product.category = "Sour Chewy Sticks"
    product.featured = True
    product.flavours = "Green Apple, Blueberry, Strawberry"
    product.description = "Monstix sour chewy sticks come in individual wrappers and matching display cartons."
    product.save()
    for i, (key, flavour, colour) in enumerate([
        ("apple", "Green Apple", "Green"),
        ("blueberry", "Blueberry", "Blue"),
        ("strawberry", "Strawberry", "Pink"),
    ]):
        for j, (kind, label) in enumerate([("box", "carton"), ("stick", "stick")]):
            Photo.objects.create(product=product, position=i*2+j,
                sample=f"m-{key}-{kind}", alt=f"Monstix {flavour} {label}",
                wrapper_colour=colour if j else "")


class Migration(migrations.Migration):
    dependencies = [("catalogue", "0004_delvor")]
    operations = [migrations.RunPython(rename)]
