from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.utils import boleh_kelola, paginasi

from .forms import PupukForm
from .models import JenisPupuk, Pupuk


def _semua_pupuk():
    return Pupuk.objects.select_related("jenis", "penambah")


def daftar(request):
    pupuk = _semua_pupuk()
    slug = request.GET.get("jenis", "")
    aktif = None
    if slug:
        aktif = get_object_or_404(JenisPupuk, slug=slug)
        pupuk = pupuk.filter(jenis=aktif)
    return render(request, "katalog/daftar.html", {
        "halaman": paginasi(request, pupuk, 6),
        "jenis_list": JenisPupuk.objects.all(),
        "aktif": aktif,
    })


def cari(request):
    kata = request.GET.get("q", "").strip()
    slug = request.GET.get("jenis", "")
    dicari = bool(kata or slug)
    hasil = _semua_pupuk() if dicari else Pupuk.objects.none()
    if kata:
        hasil = hasil.filter(
            Q(nama__icontains=kata)
            | Q(kandungan__icontains=kata)
            | Q(deskripsi__icontains=kata)
            | Q(jenis__nama__icontains=kata)
        )
    if slug:
        hasil = hasil.filter(jenis__slug=slug)
    halaman = paginasi(request, hasil, 6)
    return render(request, "katalog/cari.html", {
        "kata": kata,
        "slug": slug,
        "dicari": dicari,
        "halaman": halaman,
        "jumlah": halaman.paginator.count,
        "jenis_list": JenisPupuk.objects.all(),
    })


def detail(request, slug):
    pupuk = get_object_or_404(_semua_pupuk(), slug=slug)
    sejenis = _semua_pupuk().filter(jenis=pupuk.jenis).exclude(pk=pupuk.pk)[:3]
    return render(request, "katalog/detail.html", {"pupuk": pupuk, "sejenis": sejenis})


@login_required
def tambah(request):
    form = PupukForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        if form.is_valid():
            pupuk = form.save(commit=False)
            pupuk.penambah = request.user
            pupuk.save()
            messages.success(request, "Produk berhasil disimpan.")
            return redirect(pupuk)
        messages.error(request, "Produk belum tersimpan. Periksa kembali isian form.")
    return render(request, "katalog/form.html", {"form": form, "judul_halaman": "Tambah Produk"})


@login_required
def ubah(request, slug):
    pupuk = get_object_or_404(Pupuk, slug=slug)
    if not boleh_kelola(request.user, pupuk.penambah):
        raise PermissionDenied
    form = PupukForm(request.POST or None, request.FILES or None, instance=pupuk)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Perubahan produk berhasil disimpan.")
            return redirect(pupuk)
        messages.error(request, "Perubahan belum tersimpan. Periksa kembali isian form.")
        pupuk.refresh_from_db()
    return render(request, "katalog/form.html", {"form": form, "judul_halaman": "Ubah Produk"})


@login_required
def hapus(request, slug):
    pupuk = get_object_or_404(Pupuk, slug=slug)
    if not boleh_kelola(request.user, pupuk.penambah):
        raise PermissionDenied
    if request.method == "POST":
        pupuk.delete()
        messages.success(request, "Produk berhasil dihapus.")
        return redirect("katalog:daftar")
    return render(request, "konfirmasi_hapus.html", {
        "jenis": "produk", "nama": pupuk.nama, "batal": pupuk.get_absolute_url(),
    })
