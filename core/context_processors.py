def identitas(request):
    """Identitas website yang dipakai di semua template."""
    return {
        "SITUS": {
            "nama": "Lumbung Pupuk",
            "slogan": "Katalog pupuk untuk petani",
            "email": "halo@lumbungpupuk.example.com",
            "telepon": "(021) 0000-0000",
            "alamat": "Jl. Contoh Tani No. 10, Desa Contoh, Indonesia",
            "jam": "Senin–Sabtu, 07.00–16.00 WIB",
            "instagram": "@lumbungpupuk.contoh",
        }
    }
