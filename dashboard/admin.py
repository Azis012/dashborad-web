from django.contrib import admin
from .models import Device, PhReading

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("device_id", "pairing_code", "is_claimed", "owner", "wa_number", "created_at")
    search_fields = ("device_id", "pairing_code", "wa_number")


@admin.register(PhReading)
class PhReadingAdmin(admin.ModelAdmin):
    list_display = ("device", "ph", "timestamp", "created_at")
    list_filter = ("device",)
    search_fields = ("device__device_id",)
