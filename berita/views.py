from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from core.utils import boleh_kelola, paginasi

from .forms import BeritaForm
from .models import Berita, Kategori


def _semua_berita():
    return Berita.objects.select_related("kategori", "penulis")


def daftar(request):
    berita = _semua_berita()
    slug = request.GET.get("kategori", "")
    aktif = None
    if slug:
        aktif = get_object_or_404(Kategori, slug=slug)
        berita = berita.filter(kategori=aktif)
    return render(request, "berita/daftar.html", {
        "halaman": paginasi(request, berita, 6),
        "kategori_list": Kategori.objects.all(),
        "aktif": aktif,
    })


def detail(request, slug):
    berita = get_object_or_404(_semua_berita(), slug=slug)
    terkait = _semua_berita().filter(kategori=berita.kategori).exclude(pk=berita.pk)[:3]
    return render(request, "berita/detail.html", {"berita": berita, "terkait": terkait})


@login_required
def tambah(request):
    form = BeritaForm(request.POST or None, request.FILES or None, user=request.user)
    if request.method == "POST":
        if form.is_valid():
            berita = form.save(commit=False)
            berita.penulis = request.user
            berita.save()
            messages.success(request, "Berita berhasil disimpan.")
            return redirect(berita)
        messages.error(request, "Berita belum tersimpan. Periksa kembali isian form.")
    return render(request, "berita/form.html", {"form": form, "judul_halaman": "Tulis Berita"})


@login_required
def ubah(request, slug):
    berita = get_object_or_404(Berita, slug=slug)
    if not boleh_kelola(request.user, berita.penulis):
        raise PermissionDenied
    form = BeritaForm(request.POST or None, request.FILES or None, instance=berita, user=request.user)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Perubahan berita berhasil disimpan.")
            return redirect(berita)
        messages.error(request, "Perubahan belum tersimpan. Periksa kembali isian form.")
        # Form yang gagal sudah mengubah objek di memori; muat ulang untuk judul halaman.
        berita.refresh_from_db()
    return render(request, "berita/form.html", {"form": form, "judul_halaman": "Ubah Berita", "berita": berita})


@login_required
def hapus(request, slug):
    berita = get_object_or_404(Berita, slug=slug)
    if not boleh_kelola(request.user, berita.penulis):
        raise PermissionDenied
    if request.method == "POST":
        berita.delete()
        messages.success(request, "Berita berhasil dihapus.")
        return redirect("berita:daftar")
    return render(request, "konfirmasi_hapus.html", {
        "jenis": "berita", "nama": berita.judul, "batal": berita.get_absolute_url(),
    })
