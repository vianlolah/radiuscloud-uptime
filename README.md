# RadiusCloud public web monitor

[Hasil pemeriksaan GitHub Actions](https://github.com/vianlolah/radiuscloud-uptime/actions/workflows/uptime.yml)

Pemantauan eksternal untuk dua situs publik. Tidak ada kode aplikasi, kredensial
RadiusCloud, akses database, backup, atau langkah deploy di repositori ini.

| Lingkungan | Situs | Jadwal | Pratinjau |
|---|---|---|---|
| Produksi | radius.appku.cloud | Setiap 15 menit | Nonaktif |
| Staging | staging.radius.appku.cloud | Setiap 30 menit | Aktif |

Jadwal mengikuti menit 07/22/37/52 untuk produksi dan 07/37 untuk staging;
GitHub dapat menunda eksekusi. Pemicu manual memeriksa keduanya.
Lihat waktu aktual dan hasil setiap alamat pada ringkasan run.

Satu GET HTTPS tanpa login, redirect atau retry per alamat: `/health` harus
menjawab 200 dengan layanan web yang benar dan status ready; `/runtime-config.json`
harus menjawab 200 dengan host, mode pratinjau dan rilis yang diharapkan.
Acuan saat ini: v3.0.31, tanggal 2026-12-05. Sesuaikan EXPECTED_RELEASE saat
rilis resmi berubah. Versi berbeda bukan bukti layanan mati.

Jika koneksi, TLS, atau pembacaan tidak selesai, hasilnya tidak konklusif.
Jika runner GitHub tidak mulai, belum ada pengamatan. Hasil hijau adalah
bukti web publik saja, bukan bukti transaksi, login RADIUS, atau backup.
Tidak ada notifikasi ke pelanggan atau penyimpanan isi respons.

Workflow hanya menggunakan runner Linux standar untuk repositori publik.
Jangan menjadikan repositori ini privat atau mengganti runner dengan runner
berbayar tanpa meninjau biaya. Periksa apakah jadwal masih aktif jika
repositori lama tidak memiliki aktivitas.
