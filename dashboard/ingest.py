import requests
from datetime import datetime
from django.utils.timezone import make_aware

from .models import Device, PhReading

PH_SOURCE_ENDPOINT = "https://240d6c5a-085e-4090-9e99-77c9e41ddc06-00-1p1eomiap7bc6.picard.replit.dev/api/get_ph"

def ingest_ph_for_device(device: Device):
    """
    Versi sederhana:
    - ambil list pH dari endpoint
    - simpan ke DB kalau belum ada timestamp yang sama
    Catatan: endpoint kamu sekarang belum ada device_id per record.
    Kalau nanti API sudah multi-device, endpoint harus pakai device_id.
    """
    r = requests.get(PH_SOURCE_ENDPOINT, timeout=10)
    r.raise_for_status()
    items = r.json().get("data", []) or []

    # insert newest first
    for it in items:
        ph = float(it["ph"])
        ts_str = it["timestamp"]  # "YYYY-MM-DD HH:MM:SS"
        ts = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
        ts = make_aware(ts)

        # hindari duplikasi timestamp
        if not PhReading.objects.filter(device=device, timestamp=ts).exists():
            PhReading.objects.create(device=device, ph=ph, timestamp=ts)
