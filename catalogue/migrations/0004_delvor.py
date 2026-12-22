from django.db import migrations


def seed(apps, schema_editor):
    Photo = apps.get_model("catalogue", "ProductPhoto")
    pouch = Photo.objects.filter(sample="delvor").first()
    if not pouch:
        return
    for i, colour in enumerate(["Navy", "Plum", "Turquoise", "Red", "Green"], 1):
        Photo.objects.create(
            product_id=pouch.product_id, position=i, wrapper_colour=colour,
            sample="emerald" if colour == "Green" else colour.lower(),
            alt=f"Eclair Toffee in a yellow and {colour.lower()} wrapper",
        )


class Migration(migrations.Migration):
    dependencies = [("catalogue", "0003_wrapper")]
    operations = [migrations.RunPython(seed)]
