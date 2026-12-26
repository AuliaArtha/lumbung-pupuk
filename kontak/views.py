from django.contrib import messages
from django.shortcuts import redirect, render

from katalog.models import Pupuk

from .forms import PesanForm


def kontak(request):
    # Tombol "Tanya produk ini" mengisi subjek secara otomatis.
    pupuk = Pupuk.objects.filter(slug=request.GET.get("produk", "")).first()
    awal = {"subjek": f"Tanya produk: {pupuk.nama}"} if pupuk else None
    form = PesanForm(request.POST or None, initial=awal)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Terima kasih, pesan Anda sudah terkirim.")
            return redirect("kontak:kontak")
        messages.error(request, "Pesan belum terkirim. Periksa kembali isian form.")
    return render(request, "kontak/kontak.html", {"form": form})
