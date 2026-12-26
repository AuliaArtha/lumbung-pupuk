"""Fungsi bantu yang dipakai beberapa app."""
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator

UKURAN_MAKS_MB = 2


def validasi_ukuran_gambar(berkas):
    if berkas.size > UKURAN_MAKS_MB * 1024 * 1024:
        raise ValidationError(f"Ukuran gambar maksimal {UKURAN_MAKS_MB} MB.")


def boleh_kelola(user, pemilik):
    """Data hanya boleh diubah/dihapus oleh pemiliknya atau admin (staff)."""
    return user.is_authenticated and (user.is_staff or user == pemilik)


def paginasi(request, queryset, per_halaman):
    return Paginator(queryset, per_halaman).get_page(request.GET.get("page"))
