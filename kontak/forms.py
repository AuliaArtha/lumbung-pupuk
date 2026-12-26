from django import forms

from core.forms import BootstrapFormMixin

from .models import Pesan


class PesanForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Pesan
        fields = ["nama", "email", "subjek", "isi"]
        widgets = {"isi": forms.Textarea(attrs={"rows": 5})}
        help_texts = {"isi": "Minimal 10 karakter."}
