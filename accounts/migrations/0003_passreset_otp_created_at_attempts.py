# Generated manually to supply values for existing reset rows.

import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_passreset"),
    ]

    operations = [
        migrations.AddField(
            model_name="passreset",
            name="otp",
            field=models.CharField(default="", max_length=128),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="passreset",
            name="created_at",
            field=models.DateTimeField(
                auto_now_add=True, default=django.utils.timezone.now
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="passreset",
            name="attempts",
            field=models.PositiveBigIntegerField(default=0),
        ),
    ]
