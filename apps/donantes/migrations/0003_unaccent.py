from django.contrib.postgres.operations import UnaccentExtension
from django.db import migrations


class Migration(migrations.Migration):
    """Permite buscar nombres con o sin tildes (gonzalez = González)."""

    dependencies = [("donantes", "0002_catalogos_donantes")]
    operations = [UnaccentExtension()]
