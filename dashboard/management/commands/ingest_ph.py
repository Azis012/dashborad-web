from django.core.management.base import BaseCommand
from dashboard.models import Device
from dashboard.ingest import ingest_ph_for_device

class Command(BaseCommand):
    help = "Ingest pH history from external API into DB"

    def handle(self, *args, **options):
        devices = Device.objects.filter(is_claimed=True)
        if not devices.exists():
            self.stdout.write("No claimed devices.")
            return

        for d in devices:
            ingest_ph_for_device(d)
            self.stdout.write(f"Ingested pH for {d.device_id}")
