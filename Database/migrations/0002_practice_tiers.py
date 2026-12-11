from django.db import migrations


def seed(apps, schema_editor):
    tiers = apps.get_model("Database", "Tier")
    for i, (name, coverage, price) in enumerate([
        ("Single", "Exactly one question", 1), ("Starter", "Up to 10% of the course", 15),
        ("Quarter", "Up to 25% of the course", 39), ("Half", "Up to 50% of the course", 69),
        ("Full course", "Up to 100% of the course", 99),
    ], 1):
        tiers.objects.create(position=i, title=name, coverage=coverage, price=price)


class Migration(migrations.Migration):
    dependencies = [("Database", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
