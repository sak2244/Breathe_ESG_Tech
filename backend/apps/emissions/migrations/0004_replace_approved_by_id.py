from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("emissions", "0003_initial"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="normalizedrecord",
            name="approved_by_id",
        ),
        migrations.AddField(
            model_name="normalizedrecord",
            name="approved_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="approved_records",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
