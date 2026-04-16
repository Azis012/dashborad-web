from django.db import models
from django.conf import settings

class Device(models.Model):
    """
    1 device = 1 user (non-multi user)
    Pairing code dipakai saat register untuk meng-claim device.
    """
    device_id = models.CharField(max_length=64, unique=True)
    pairing_code = models.CharField(max_length=32, unique=True)

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="device"
    )

    wa_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    is_claimed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.device_id}"


class PhReading(models.Model):
    """
    Simpan histori pH di database agar query cepat dan bisa agregasi interval.
    """
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="ph_readings")
    ph = models.FloatField()
    timestamp = models.DateTimeField(db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["device", "timestamp"]),
        ]
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.device.device_id} {self.ph} @ {self.timestamp}"
