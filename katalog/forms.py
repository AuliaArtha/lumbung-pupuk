from django import forms

from core.forms import BootstrapFormMixin

from .models import Pupuk


class PupukForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Pupuk
        fields = ["nama", "jenis", "kandungan", "berat", "harga", "tersedia",
                  "deskripsi", "cara_pakai", "gambar"]
        widgets = {
            "deskripsi": forms.Textarea(attrs={"rows": 5}),
            "cara_pakai": forms.Textarea(attrs={"rows": 4}),
        }
        help_texts = {
            "nama": "Minimal 3 karakter.",
            "harga": "Minimal 1000, tanpa titik.",
            "deskripsi": "Minimal 30 karakter.",
            "gambar": "JPG/PNG/WEBP, maksimal 2 MB.",
        }
