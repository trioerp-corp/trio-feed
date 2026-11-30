"""1.26.2: the seeded accounts use formal Arabic without «المحل» (looked up by code, so renaming is safe)."""
from django.db import migrations

NAMES = {"ديكورات وتجهيزات المحل": "ديكورات وتجهيزات المنشأة", "جاري صاحب المحل": "جاري المالك", "إيجار المحل": "إيجار المنشأة"}


def rename(apps, schema_editor):
    Account = apps.get_model("ledger", "Account")
    for old, new in NAMES.items():
        Account.objects.filter(name=old).update(name=new)


class Migration(migrations.Migration):
    dependencies = [("ledger", "0002_msa_labels")]
    operations = [migrations.RunPython(rename, migrations.RunPython.noop)]
