from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Admin Lumbung Pupuk"
admin.site.site_title = "Admin Lumbung Pupuk"
admin.site.index_title = "Kelola data website"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("katalog/", include("katalog.urls")),
    path("berita/", include("berita.urls")),
    path("galeri/", include("galeri.urls")),
    path("kontak/", include("kontak.urls")),
    path("akun/", include("akun.urls")),
]

# Berkas media hanya dilayani Django saat DEBUG; di server diatur lewat web server.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
