# Auto migration kept for migration history compatibility.
from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('logistics_app', '0047_alter_load_trip_status'),
    ]

    operations = []
