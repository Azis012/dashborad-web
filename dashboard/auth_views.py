from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.db import transaction

from .forms import RegisterForm
from .models import Device

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            wa_number = form.cleaned_data["wa_number"]
            pairing_code = form.cleaned_data["pairing_code"]

            with transaction.atomic():
                # cari device berdasarkan pairing code
                try:
                    dev = Device.objects.select_for_update().get(pairing_code=pairing_code)
                except Device.DoesNotExist:
                    form.add_error("pairing_code", "Pairing code tidak ditemukan.")
                    return render(request, "auth/register.html", {"form": form})

                if dev.is_claimed or dev.owner_id is not None:
                    form.add_error("pairing_code", "Device sudah diklaim user lain.")
                    return render(request, "auth/register.html", {"form": form})

                # cek WA unik (optional strict)
                if Device.objects.filter(wa_number=wa_number).exists():
                    form.add_error("wa_number", "Nomor WA sudah dipakai.")
                    return render(request, "auth/register.html", {"form": form})

                user = User.objects.create_user(username=username, password=password)

                dev.owner = user
                dev.wa_number = wa_number
                dev.is_claimed = True
                dev.save()

            login(request, user)
            return redirect("dashboard:dashboard-home")

    else:
        form = RegisterForm()

    return render(request, "auth/register.html", {"form": form})
