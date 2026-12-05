from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("dashboard", "0004_event_created_by_eventregistration"),
    ]

    operations = [
        migrations.AddField(
            model_name="event",
            name="max_participants",
            field=models.PositiveIntegerField(default=100),
        ),
    ]
