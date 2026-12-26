from django import forms

from core.forms import BootstrapFormMixin

from .models import Berita


class BeritaForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Berita
        fields = ["judul", "kategori", "ringkasan", "isi", "gambar", "unggulan"]
        widgets = {"isi": forms.Textarea(attrs={"rows": 10})}
        help_texts = {
            "judul": "Minimal 10 karakter.",
            "isi": "Minimal 50 karakter.",
            "gambar": "JPG/PNG/WEBP, maksimal 2 MB.",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Hanya admin yang boleh menentukan berita unggulan di beranda.
        if not (user and user.is_staff):
            del self.fields["unggulan"]
