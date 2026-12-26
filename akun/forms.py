from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from core.forms import BootstrapFormMixin

from .models import Profil


class RegistrasiForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email ini sudah terdaftar.")
        return email


class MasukForm(BootstrapFormMixin, AuthenticationForm):
    pass


class ProfilForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Profil
        fields = ["bio", "kota", "foto"]
