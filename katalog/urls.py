from django.urls import path

from . import views

app_name = "katalog"
urlpatterns = [
    path("", views.daftar, name="daftar"),
    path("tambah/", views.tambah, name="tambah"),
    path("cari/hasil/", views.cari, name="cari"),
    path("<slug:slug>/", views.detail, name="detail"),
    path("<slug:slug>/ubah/", views.ubah, name="ubah"),
    path("<slug:slug>/hapus/", views.hapus, name="hapus"),
]
