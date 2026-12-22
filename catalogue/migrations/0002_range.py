from django.db import migrations


def seed(apps, schema_editor):
    apps.get_model("catalogue", "Company").objects.create(pk=1)
    product = apps.get_model("catalogue", "Product")
    photo = apps.get_model("catalogue", "ProductPhoto")
    for i, (name, category, images) in enumerate(
        [
            ("Mini Candy", "Candies", ["mini"]),
            ("Eclair Delvor", "Toffees", ["delvor"]),
            ("Love Candy", "Candies", ["love"]),
            ("Kesh Candy", "Candies", ["kesh", "peach"]),
            ("Zombie", "Confectionery", []),
            ("Aiteen Candy", "Candies", []),
            ("Fruity 99", "Confectionery", []),
        ]
    ):
        item = product.objects.create(
            name=name,
            category=category,
            slug=name.lower().replace(" ", "-"),
            position=i,
            featured=i < 4,
        )
        for j, image in enumerate(images):
            photo.objects.create(
                product=item,
                sample=image,
                position=j,
                alt=name
                + (" individual wrapper concept" if j else " packaging concept"),
            )


class Migration(migrations.Migration):
    dependencies = [("catalogue", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
