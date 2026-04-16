from django.http import JsonResponse
import requests

# =========================================================
# Sumber data pH (API sensor / IoT)
# =========================================================
PH_SOURCE_ENDPOINT = (
    "https://240d6c5a-085e-4090-9e99-77c9e41ddc06-00-1p1eomiap7bc6.picard.replit.dev/api/get_ph"
)

# =========================================================
# API: Histori pH untuk Grafik Dashboard
# Endpoint:
#   /api/ph-history?bucket=minute|hour|day|month&limit=300
# =========================================================
def ph_history_api(request):
    bucket = request.GET.get("bucket", "hour")
    limit = request.GET.get("limit", 300)

    try:
        limit = int(limit)
        if limit <= 0:
            limit = 300
    except ValueError:
        limit = 300

    try:
        # Ambil data dari API sensor
        res = requests.get(PH_SOURCE_ENDPOINT, timeout=10)
        res.raise_for_status()

        data = res.json().get("data", [])

        # Pastikan data berbentuk list
        if not isinstance(data, list):
            data = []

        # Batasi jumlah data (frontend sudah handle sorting)
        data = data[:limit]

        return JsonResponse({
            "bucket": bucket,
            "count": len(data),
            "data": data
        })

    except Exception as e:
        # Jangan bikin Django crash, cukup kirim error JSON
        return JsonResponse({
            "bucket": bucket,
            "count": 0,
            "data": [],
            "error": str(e)
        }, status=500)
