// Cegah form terkirim dua kali: nonaktifkan tombol setelah dikirim.
document.querySelectorAll('form[method="post"]').forEach(function (form) {
  form.addEventListener('submit', function () {
    form.querySelectorAll('button').forEach(function (tombol) { tombol.disabled = true; });
  });
});
