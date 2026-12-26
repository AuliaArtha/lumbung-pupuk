from django.urls import path

from . import views

app_name = "akun"
urlpatterns = [
    path("daftar/", views.registrasi, name="registrasi"),
    path("masuk/", views.Masuk.as_view(), name="login"),
    path("keluar/", views.Keluar.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profil/", views.ubah_profil, name="profil"),
]
