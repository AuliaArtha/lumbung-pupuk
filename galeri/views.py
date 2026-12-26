from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from core.utils import boleh_kelola, paginasi

from .forms import FotoForm
from .models import Foto


def daftar(request):
    foto = Foto.objects.select_related("pengunggah")
    return render(request, "galeri/daftar.html", {"halaman": paginasi(request, foto, 9)})


@login_required
def tambah(request):
    form = FotoForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        if form.is_valid():
            foto = form.save(commit=False)
            foto.pengunggah = request.user
            foto.save()
            messages.success(request, "Foto berhasil diunggah.")
            return redirect("galeri:daftar")
        messages.error(request, "Foto belum terunggah. Periksa kembali isian form.")
    return render(request, "galeri/form.html", {"form": form, "judul_halaman": "Unggah Foto"})


@login_required
def ubah(request, pk):
    foto = get_object_or_404(Foto, pk=pk)
    if not boleh_kelola(request.user, foto.pengunggah):
        raise PermissionDenied
    form = FotoForm(request.POST or None, request.FILES or None, instance=foto)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Data foto berhasil diubah.")
            return redirect("galeri:daftar")
        messages.error(request, "Perubahan belum tersimpan. Periksa kembali isian form.")
    return render(request, "galeri/form.html", {"form": form, "judul_halaman": "Ubah Foto"})


@login_required
def hapus(request, pk):
    foto = get_object_or_404(Foto, pk=pk)
    if not boleh_kelola(request.user, foto.pengunggah):
        raise PermissionDenied
    if request.method == "POST":
        foto.delete()
        messages.success(request, "Foto berhasil dihapus.")
        return redirect("galeri:daftar")
    return render(request, "konfirmasi_hapus.html", {
        "jenis": "foto", "nama": foto.judul, "batal": reverse("galeri:daftar"),
    })
