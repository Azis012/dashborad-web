from django.urls import path
from .views import home, prediksi
from .api_views import ph_history_api
from .auth_views import register_view

app_name = "dashboard"

urlpatterns = [
    path("", home, name="dashboard-home"),
    path("prediksi/", prediksi, name="prediksi"),

    # auth
    path("register/", register_view, name="register"),

    # api
    path("api/ph-history", ph_history_api, name="ph-history"),
]
