from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from core.utils import paginasi

from .forms import MasukForm, ProfilForm, RegistrasiForm
from .models import Profil


class Masuk(LoginView):
    template_name = "akun/login.html"
    authentication_form = MasukForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f"Selamat datang, {form.get_user().username}.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Gagal masuk. Periksa username dan password Anda.")
        return super().form_invalid(form)


class Keluar(LogoutView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        messages.success(request, "Anda sudah keluar.")
        return response


def registrasi(request):
    if request.user.is_authenticated:
        return redirect("akun:dashboard")
    form = RegistrasiForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            login(request, form.save())
            messages.success(request, "Akun berhasil dibuat.")
            return redirect("akun:dashboard")
        messages.error(request, "Registrasi gagal. Periksa kembali isian form.")
    return render(request, "akun/registrasi.html", {"form": form})


@login_required
def dashboard(request):
    berita = request.user.berita.select_related("kategori")
    profil, _ = Profil.objects.get_or_create(user=request.user)
    return render(request, "akun/dashboard.html", {
        "profil": profil,
        "halaman": paginasi(request, berita, 5),
        "jumlah_berita": berita.count(),
        "pupuk_saya": request.user.pupuk.select_related("jenis"),
        "jumlah_foto": request.user.foto.count(),
    })


@login_required
def ubah_profil(request):
    profil, _ = Profil.objects.get_or_create(user=request.user)
    form = ProfilForm(request.POST or None, request.FILES or None, instance=profil)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Profil berhasil diperbarui.")
            return redirect("akun:dashboard")
        messages.error(request, "Profil belum tersimpan. Periksa kembali isian form.")
    return render(request, "akun/profil.html", {"form": form})
