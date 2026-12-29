# 06-sign --- Pembesaran Tanda Tangan dan Penempatan yang Boleh Melintasi Nama Dokter

Dokumen ini melanjutkan `05-sign.md` untuk aplikasi **SIMPEL MERGER
SIGN**. Baca `01-sign.md` sampai `05-sign.md` bersama dokumen ini
sebelum mengubah kode. Pertahankan seluruh aturan sebelumnya yang tidak
bertentangan. Instruksi terbaru ini memperbarui aturan ukuran dan
penempatan visual tanda tangan: tanda tangan boleh melintasi sebagian
bounding box nama dokter, tetapi nama tetap harus dapat dibaca.

## 1. Target perubahan

-   Perbarui `simpel_merger_sign.py`.
-   Fokus pada ukuran visual PNG tanda tangan dan penentuan posisi
    akhir.
-   Gunakan bounding box tinta PNG setelah mengabaikan margin transparan
    sebagai dasar perhitungan ukuran.
-   Pertahankan algoritma deteksi penanda, deteksi nama dokter,
    pencocokan PNG, dan identifikasi area tanggal/teks yang sudah
    berjalan.
-   Jangan menghapus file atau folder apa pun.
-   Jangan mengubah atau menimpa PNG sumber maupun PDF sumber.

## 2. Ukuran tanda tangan berdasarkan bounding box tinta

1.  Gunakan bounding box piksel tinta/area terlihat dari alpha channel,
    bukan dimensi kanvas PNG asli.
2.  Abaikan margin transparan pada saat menghitung ukuran visual.
3.  Pertahankan alpha channel saat crop dan saat menyisipkan PNG ke PDF.
4.  Pertahankan rasio aspek gambar hasil crop.
5.  Hitung ukuran tanda tangan secara dinamis berdasarkan ruang yang
    tersedia pada setiap halaman.
6.  Jangan menggunakan faktor pembesaran tetap untuk semua dokter atau
    semua PDF.
7.  Optimalkan ukuran agar tanda tangan tampak jelas dan proporsional,
    tanpa keluar dari batas aman dokumen.
8.  Jika gambar PNG memiliki noise transparansi, gunakan ambang alpha
    yang wajar tanpa menghilangkan goresan tanda tangan yang tipis.

## 3. Area penempatan yang lebih luas

1.  Jangan membatasi area tanda tangan hanya pada ruang kosong di antara
    blok tanggal dan nama dokter.
2.  Gunakan area gabungan yang mempertimbangkan:
    -   ruang kosong di bawah blok tanggal/teks;
    -   area di sekitar dan sebagian di atas bounding box nama dokter;
    -   posisi penanda `Tanda Tangan & Nama Jelas Dokter`;
    -   batas halaman dan elemen dokumen lain yang harus tetap terlihat.
3.  Area gabungan harus ditentukan dari koordinat aktual setiap halaman,
    bukan koordinat atau ukuran tetap.
4.  Nama dokter boleh menjadi bagian dari area yang dilintasi tanda
    tangan.
5.  Jangan memperluas area ke bagian dokumen yang tidak berkaitan atau
    menutupi teks medis penting.
6.  Simpan koordinat area gabungan dan alasan pemilihannya agar dapat
    ditelusuri melalui log.

## 4. Tanda tangan boleh melintasi nama dokter

1.  Izinkan gambar tanda tangan melintasi sebagian bounding box nama
    dokter.
2.  Tanda tangan boleh berada di atas sebagian teks nama, seperti
    praktik tanda tangan manual pada dokumen.
3.  Jangan lagi menolak penyisipan hanya karena bounding box gambar
    beririsan dengan bounding box nama dokter.
4.  Gunakan PNG transparan sehingga hanya goresan tanda tangan yang
    terlihat; area transparan tidak boleh menghasilkan kotak putih.
5.  Tempatkan tanda tangan dengan ukuran dan posisi yang membuat goresan
    terlihat natural, bukan sekadar menempel di ruang kosong.
6.  Tetap pastikan nama dokter masih dapat dibaca. Jangan menutupi
    seluruh nama atau membuat identitas dokter tidak dapat dikenali.
7.  Jika perlu, sesuaikan posisi atau ukuran sedikit demi sedikit sampai
    didapat keseimbangan antara ukuran tanda tangan dan keterbacaan
    nama.
8.  Jangan mengubah teks nama dokter, menghapus teks, atau memindahkan
    elemen PDF untuk memberi ruang tanda tangan.

## 5. Optimasi ukuran dan posisi

1.  Hitung skala maksimum berdasarkan bounding box tinta PNG dan batas
    area gabungan yang tersedia.
2.  Pertahankan rasio aspek selama pembesaran.
3.  Pertimbangkan posisi horizontal nama dokter dan penanda untuk
    menentukan alignment tanda tangan.
4.  Utamakan ukuran visual yang lebih besar dibanding hasil sebelumnya,
    selama nama dokter masih terbaca dan elemen penting lain tidak
    tertutup.
5.  Jangan menetapkan target ukuran absolut atau persentase pembesaran
    yang sama untuk seluruh dokumen.
6.  Jika terdapat ruang vertikal terbatas, manfaatkan ruang horizontal
    yang tersedia secara proporsional tanpa meregangkan gambar.
7.  Jangan menempatkan gambar keluar dari halaman.
8.  Jangan menutupi blok tanggal secara berlebihan. Jika goresan sedikit
    melintasi area tanggal, evaluasi hasil render; hindari sampai
    tanggal sulit dibaca.
9.  Jangan menyisipkan tanda tangan jika tidak ada ukuran/posisi yang
    memenuhi keterbacaan minimum dan batas halaman.

## 6. Aturan keterbacaan

Sebelum menyatakan penyisipan berhasil, validasi hasil render halaman:

-   goresan tanda tangan tampak cukup besar dan jelas;
-   nama dokter masih dapat dibaca;
-   nama tidak tertutup seluruhnya oleh goresan;
-   tanggal tetap dapat dibaca;
-   penanda `Tanda Tangan & Nama Jelas Dokter` tetap dapat dikenali;
-   transparansi PNG tetap terjaga;
-   tanda tangan tidak menutupi informasi medis atau elemen penting
    lain.

Pemeriksaan overlap terhadap nama dokter kini bersifat **peringatan dan
evaluasi keterbacaan**, bukan larangan mutlak. Overlap dengan teks medis
penting atau keluar dari batas halaman tetap harus dicegah.

Jika memungkinkan, lakukan render PDF ke gambar dan periksa hasilnya
secara visual. Jangan hanya mengandalkan perhitungan bounding box.

## 7. Logging

Untuk setiap tanda tangan, catat:

-   PDF dan nomor halaman;
-   nama dokter yang terdeteksi;
-   PNG yang digunakan;
-   bounding box tinta sebelum dan sesudah crop;
-   dimensi area gabungan;
-   dimensi visual tanda tangan sebelum dan sesudah pembesaran;
-   faktor skala;
-   koordinat penempatan akhir;
-   besaran overlap dengan bounding box nama dokter;
-   hasil evaluasi keterbacaan nama;
-   hasil pemeriksaan tanggal, penanda, dan elemen penting;
-   status berhasil atau gagal beserta alasannya.

Jangan mencatat overlap nama sebagai kegagalan otomatis. Jelaskan apakah
overlap masih dapat diterima setelah pemeriksaan keterbacaan.

## 8. Pengujian dan kriteria penerimaan

Uji dengan salinan PDF dan PNG, bukan dengan mengubah sumber. Minimal
pastikan:

1.  Ukuran dihitung berdasarkan area tinta, bukan kanvas PNG.
2.  Margin transparan tidak menyebabkan tanda tangan tampak kecil.
3.  Transparansi PNG tetap terjaga di PDF.
4.  Rasio aspek tidak berubah.
5.  Tanda tangan dapat diperbesar melampaui ukuran hasil sebelumnya jika
    area dokumen memungkinkan.
6.  Area penempatan tidak dibatasi hanya pada ruang antara tanggal dan
    nama.
7.  Goresan tanda tangan boleh melintasi sebagian nama dokter.
8.  Nama dokter tetap dapat dibaca setelah penyisipan.
9.  Tanggal dan penanda tetap dapat dikenali.
10. Informasi medis penting tidak tertutup.
11. Gambar tidak keluar dari batas halaman.
12. Posisi dan ukuran menyesuaikan layout aktual setiap PDF.
13. PNG dan PDF sumber tidak berubah.
14. Eksekusi ulang tidak menggandakan tanda tangan.
15. Hasil render diperiksa secara visual jika tooling tersedia.

## 9. Contoh nama hanya ilustrasi

`dr. Ragil Adi Sampurna, Sp. N` hanya contoh. Nama dokter, gelar,
koordinat, ukuran, dan posisi tanda tangan harus diperoleh atau dihitung
secara dinamis dari PDF yang sedang diproses. Jangan hardcode contoh
tersebut atau data dari satu pasien tertentu.

## 10. Batasan perubahan dan laporan implementasi

-   Pertahankan seluruh aturan `01-sign.md` sampai `05-sign.md` yang
    tidak bertentangan.
-   Jangan mengulang atau merombak fungsi deteksi dokter dan pencocokan
    PNG yang sudah berhasil.
-   Jangan menghapus file/folder atau mengubah PDF/PNG sumber.
-   Setelah implementasi, laporkan fungsi yang diperbarui, cara
    menghitung bounding box tinta, cara menentukan area gabungan,
    strategi pembesaran dan penempatan, hasil pemeriksaan keterbacaan,
    hasil render/pengujian yang benar-benar dijalankan, serta kondisi
    yang masih memerlukan pemeriksaan manual.
