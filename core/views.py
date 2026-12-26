from django.db.models import Count
from django.shortcuts import render

from berita.models import Berita
from galeri.models import Foto
from katalog.models import JenisPupuk, Pupuk


def beranda(request):
    konteks = {
        "pupuk_terbaru": Pupuk.objects.select_related("jenis")[:6],
        "berita_terbaru": Berita.objects.select_related("kategori", "penulis")[:3],
        "foto_terbaru": Foto.objects.all()[:6],
        "jenis_list": JenisPupuk.objects.annotate(jumlah=Count("produk")),
    }
    return render(request, "core/beranda.html", konteks)


def tentang(request):
    return render(request, "core/tentang.html")
