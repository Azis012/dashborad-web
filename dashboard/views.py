import requests
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import PhReading
from django.utils.timezone import localtime
from django.contrib import messages
from django.contrib.auth.models import User


PH_SOURCE_ENDPOINT = "https://240d6c5a-085e-4090-9e99-77c9e41ddc06-00-1p1eomiap7bc6.picard.replit.dev/api/get_ph"
PH_SOURCE_URL = "https://240d6c5a-085e-4090-9e99-77c9e41ddc06-00-1p1eomiap7bc6.picard.replit.dev/api/get_ph"
PREDICTIONS_URL = "https://0c72c5e6-c8a2-4c38-af54-30b9ecd07b65-00-xs2kmvkqh478.pike.replit.dev:8080/api/predictions"
PRED_ENDPOINT = "https://0c72c5e6-c8a2-4c38-af54-30b9ecd07b65-00-xs2kmvkqh478.pike.replit.dev:8080/api/predictions"

def fetch_ph_history():
    """
    Endpoint pH:
    { "data": [ {"ph": 3.46, "timestamp": "2026-01-20 14:18:58"}, ... ] }
    """
    try:
        r = requests.get(PH_SOURCE_URL, timeout=8)
        r.raise_for_status()
        j = r.json()
        data = j.get("data", []) or []
        out = []
        for it in data:
            ts = it.get("timestamp")
            ph = it.get("ph")
            if ts is None or ph is None:
                continue
            try:
                out.append({"timestamp": str(ts), "ph": float(ph)})
            except Exception:
                continue
        return out
    except Exception as e:
        print("Gagal ambil pH history:", e)
        return []


def fetch_predictions():
    """
    Endpoint predictions:
    [ {"id":203,"ph":4.163,"timestamp":"2026-01-20T09:30:38.993612+00:00"}, ... ]
    """
    try:
        r = requests.get(PREDICTIONS_URL, timeout=10)
        r.raise_for_status()
        raw = r.json() or []
        out = []
        for it in raw:
            ts = it.get("timestamp")
            ph = it.get("ph")
            if ts is None or ph is None:
                continue
            try:
                out.append({"timestamp": str(ts), "ph": float(ph)})
            except Exception:
                continue
        return out
    except Exception as e:
        print("Gagal ambil predictions:", e)
        return []


def iso_to_pretty(ts: str):
    """
    "2026-01-20T09:30:38.993612+00:00" -> "2026-01-20 09:30:38"
    """
    s = str(ts).replace("T", " ")
    if "." in s:
        s = s.split(".", 1)[0]
    if "+" in s:
        s = s.split("+", 1)[0]
    if "Z" in s:
        s = s.replace("Z", "")
    return s.strip()


def summary_context():
    """
    Context untuk kartu ringkasan (dipakai Dashboard + Prediksi)
    """
    ph_data = fetch_ph_history()
    latest = max(ph_data, key=lambda x: x["timestamp"]) if ph_data else None

    wa_servers = [
        {"label": "WA Server #1", "number": "+62 822-4858-0640", "status": "online"},
        {"label": "WA Server #2", "number": "+62 857-9988-7711", "status": "online"},
    ]

    return {
        "wa_servers": wa_servers,
        "latest_ph": latest["ph"] if latest else None,
        "latest_ts": latest["timestamp"] if latest else None,
    }


@login_required
def home(request):
    user = request.user
    device = getattr(user, "device", None)

    latest_ph = None
    latest_ts = None

    if device:
        last = PhReading.objects.filter(device=device).order_by("-timestamp").first()
        if last:
            latest_ph = round(last.ph, 3)
            latest_ts = localtime(last.timestamp).strftime("%Y-%m-%d %H:%M:%S")

    context = {
        "latest_ph": latest_ph,
        "latest_ts": latest_ts,
        "wa_servers": [
            {"label": "WA Server #1", "number": "6282248580640", "status": "online"},
            {"label": "WA Server #2", "number": "6281233445566", "status": "online"},
        ],
    }
    return render(request, "dashboard/home.html", context)

@login_required
def ph_history_api(request):
    data = fetch_ph_history()
    data.sort(key=lambda x: x["timestamp"])  # ascending buat chart
    return JsonResponse({"data": data})

@login_required
def prediksi(request):
    user = request.user
    device = getattr(user, "device", None)

    latest_ph = None
    latest_ts = None
    if device:
        last = PhReading.objects.filter(device=device).order_by("-timestamp").first()
        if last:
            latest_ph = round(last.ph, 3)
            latest_ts = localtime(last.timestamp).strftime("%Y-%m-%d %H:%M:%S")

    predictions = []
    try:
        r = requests.get(PRED_ENDPOINT, timeout=10)
        r.raise_for_status()
        arr = r.json() or []

        # sort DESC by timestamp (terbaru di atas)
        arr.sort(key=lambda x: str(x.get("timestamp", "")), reverse=True)

        for it in arr[:200]:
            ts = str(it.get("timestamp", ""))
            ph = round(float(it.get("ph", 0)), 3)
            predictions.append({
                "ph": ph,
                "ts_full": ts,
                "ts_short": ts[0:16].replace("T", " ") if "T" in ts else ts,
            })
    except Exception:
        predictions = []

    context = {
        "latest_ph": latest_ph,
        "latest_ts": latest_ts,
        "predictions": predictions,
        "predictions_count": len(predictions),
        "wa_servers": [
            {"label": "WA Server #1", "number": "6282248580640", "status": "online"},
            {"label": "WA Server #2", "number": "6281233445566", "status": "online"},
        ],
    }
    return render(request, "dashboard/prediksi.html", context)

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()
        wa_number = request.POST.get("wa_number", "").strip()
        pairing_code = request.POST.get("pairing_code", "").strip().upper()

        # cek device_id dari API
        device_id_from_api = None
        try:
            r = requests.get(PH_SOURCE_ENDPOINT, timeout=10)
            r.raise_for_status()
            data = r.json().get("data", [])
            if data:
                device_id_from_api = str(data[0].get("device_id", "")).upper()
        except:
            pass

        if not device_id_from_api or pairing_code != device_id_from_api:
            return render(request, "auth/register.html", {
                "error_pairing": "Pairing code tidak ditemukan.",
                "username": username,
                "wa_number": wa_number,
                "pairing_code": pairing_code,
            })

        if User.objects.filter(username=username).exists():
            return render(request, "auth/register.html", {
                "error_username": "Username sudah dipakai.",
                "wa_number": wa_number,
                "pairing_code": pairing_code,
            })

        user = User.objects.create_user(username=username, password=password)
        messages.success(request, "Register berhasil. Silakan login.")
        return redirect("login")

    return render(request, "auth/register.html")
