from django import forms

from core.forms import BootstrapFormMixin

from .models import Foto


class FotoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Foto
        fields = ["judul", "keterangan", "gambar"]
        help_texts = {"gambar": "JPG/PNG/WEBP, maksimal 2 MB."}
