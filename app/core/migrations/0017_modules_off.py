from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0016_trial_extra"),
    ]

    operations = [
        migrations.AddField(
            model_name="companysettings",
            name="modules_off",
            field=models.JSONField(blank=True, default=list, verbose_name="أجزاء أغلقها Trio License"),
        ),
    ]
