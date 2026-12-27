# 04-sign --- Penentuan Area Kosong dan Penyisipan PNG Tanda Tangan

Dokumen ini merupakan lanjutan dari `03-sign.md` untuk aplikasi **SIMPEL
MERGER SIGN**. Baca `01-sign.md`, `02-sign.md`, `03-sign.md`, dan
dokumen ini sebelum mengubah kode. Pertahankan seluruh aturan sebelumnya
yang tidak bertentangan.

Fokus instruksi ini adalah memperbaiki penentuan area kosong untuk tanda
tangan. Deteksi penanda, deteksi nama dokter, penggabungan baris nama,
dan pencocokan PNG yang sudah berjalan harus dipertahankan kecuali
ditemukan bug yang terbukti.

## 1. File dan batas perubahan

-   Perbarui `simpel_merger_sign.py`.
-   Periksa fungsi yang saat ini menghitung ruang tanda tangan dan
    menentukan koordinat penyisipan.
-   Jangan merombak ulang proses pemindaian PDF, pengurutan array
    target, deteksi nama dokter, atau pencocokan PNG yang sudah
    berhasil.
-   Utamakan perubahan pada fungsi penentuan area tanda tangan dan
    fungsi penyisipan gambar.
-   Jangan menghapus file atau folder apa pun.

## 2. Deteksi koordinat nama dokter

Untuk setiap dokter yang sudah berhasil diidentifikasi:

1.  Gunakan koordinat bounding box nama dokter yang telah disimpan pada
    proses deteksi sebelumnya.
2.  Pastikan koordinat tersebut berasal dari halaman dan PDF yang sama
    dengan penanda tanda tangan.
3.  Simpan nomor halaman, bounding box nama, teks nama asli, dan nama
    hasil normalisasi.
4.  Jangan menghitung ulang koordinat nama dengan perkiraan tetap jika
    koordinat aktual sudah tersedia.
5.  Pastikan sistem koordinat konsisten dengan library PDF yang
    digunakan, termasuk arah sumbu Y dan kemungkinan rotasi halaman.

## 3. Deteksi blok tanggal atau teks di atas nama dokter

1.  Periksa blok teks pada halaman yang sama dan berada tepat di atas
    bounding box nama dokter.
2.  Identifikasi blok tanggal, misalnya teks lokasi dan tanggal, atau
    teks lain yang menjadi batas atas area tanda tangan.
3.  Jangan hardcode teks tanggal, nama kota, format tanggal, maupun isi
    kalimat tertentu.
4.  Gunakan koordinat aktual dan urutan baca untuk menentukan blok
    terdekat yang relevan.
5.  Jika terdapat beberapa blok teks di atas nama, pilih blok yang
    paling relevan berdasarkan kedekatan vertikal dan keselarasan
    horizontal.
6.  Hindari memilih teks dari kolom atau bagian dokumen lain.
7.  Simpan bounding box blok tanggal/teks terpilih beserta teks aslinya.
8.  Jika tidak ditemukan blok tanggal, evaluasi blok teks terdekat di
    atas nama secara hati-hati. Jika batas atas area tanda tangan tidak
    dapat ditentukan dengan aman, jangan menebak.

## 4. Hitung ruang kosong kandidat tanda tangan

1.  Hitung ruang vertikal di antara batas bawah bounding box blok
    tanggal/teks terpilih dan batas atas bounding box nama dokter.

2.  Secara konseptual, ruang vertikal tersedia adalah:

    `available_height = doctor_name_bbox.y0 - upper_text_bbox.y1`

    Sesuaikan rumus dengan sistem koordinat library PDF yang digunakan.
    Pastikan hasilnya positif hanya jika memang terdapat ruang kosong.

3.  Hitung juga batas horizontal yang aman berdasarkan keselarasan blok
    tanggal dan nama dokter, serta batas halaman.

4.  Jadikan area di antara kedua blok tersebut sebagai kandidat area
    tanda tangan.

5.  Jangan menghitung ruang di antara nama dokter dan penanda
    `Tanda Tangan & Nama Jelas Dokter` sebagai ruang tanda tangan utama
    apabila kedua elemen memang berdekatan.

6.  Jangan menganggap ruang kosong selalu tersedia atau memiliki ukuran
    yang sama pada semua PDF.

7.  Simpan koordinat area kandidat, lebar, tinggi, dan sumber batas
    atas/bawah yang digunakan.

8.  Jika koordinat bertumpang tindih, ruang bernilai nol/negatif, atau
    batas area tidak meyakinkan, tandai tidak aman dan jangan
    menyisipkan gambar.

## 5. Sesuaikan ukuran PNG dengan ruang yang tersedia

1.  Baca dimensi asli PNG dan pertahankan rasio aspek.
2.  Sesuaikan ukuran gambar berdasarkan lebar dan tinggi area kandidat
    yang benar-benar tersedia.
3.  Terapkan batas ukuran maksimum agar gambar tidak melampaui area
    kandidat atau batas halaman.
4.  Jangan meregangkan gambar secara terpisah pada sumbu horizontal dan
    vertikal.
5.  Jika diperlukan, sisakan margin aman dari tanggal dan nama dokter.
6.  Posisikan gambar di dalam area kandidat dengan alignment yang
    konsisten dan sesuai tata letak dokumen.
7.  Jangan memakai ukuran gambar atau koordinat absolut yang di-hardcode
    untuk seluruh dokumen.
8.  Jika PNG terlalu besar atau ruang terlalu kecil untuk menghasilkan
    tanda tangan yang masih terlihat jelas, tandai gagal dengan alasan
    yang spesifik.

## 6. Pertahankan transparansi dan kualitas PNG

1.  Pertahankan kanal alpha/transparansi PNG.
2.  Jangan mengubah latar transparan menjadi kotak putih.
3.  Jangan mengubah warna atau bentuk tanda tangan secara tidak perlu.
4.  Pertahankan rasio aspek dan kualitas gambar yang memadai.
5.  Pastikan metode penyisipan PDF mendukung transparansi. Jika library
    membutuhkan konversi perantara, gunakan cara yang mempertahankan
    alpha channel.
6.  Jangan mengubah file PNG sumber.

## 7. Lindungi tanggal dan nama dokter

Sebelum menyisipkan gambar, pastikan:

-   bounding box gambar sepenuhnya berada di dalam area kandidat;
-   gambar tidak bertumpang tindih dengan bounding box tanggal/teks di
    atas;
-   gambar tidak bertumpang tindih dengan bounding box nama dokter;
-   gambar tidak menutupi penanda `Tanda Tangan & Nama Jelas Dokter`;
-   gambar tidak keluar dari batas halaman;
-   gambar tidak menutupi isi medis atau elemen penting lainnya.

Lakukan pemeriksaan overlap menggunakan koordinat bounding box, bukan
hanya perkiraan visual. Jika terjadi overlap atau margin aman tidak
terpenuhi, jangan menyisipkan gambar.

## 8. Jika ruang tidak mencukupi

1.  Jangan memaksakan penyisipan tanda tangan.
2.  Jangan memperkecil gambar tanpa batas hingga tanda tangan tidak
    terbaca.
3.  Jangan memindahkan tanggal, nama dokter, atau penanda.
4.  Catat PDF, halaman, nama dokter, ukuran ruang yang tersedia, ukuran
    PNG yang dibutuhkan, dan alasan kegagalan.
5.  Lanjutkan pemrosesan area tanda tangan lain atau PDF berikutnya jika
    aman.
6.  Jangan membuat output final seolah-olah seluruh tanda tangan
    berhasil dipasang. Ikuti kebijakan output pada dokumen sebelumnya
    dan laporkan status parsial secara jelas.

## 9. Logging yang wajib ditambahkan

Untuk setiap area tanda tangan, catat:

-   nama PDF dan nomor halaman;
-   nama dokter;
-   bounding box nama dokter;
-   teks dan bounding box blok tanggal/teks di atas nama;
-   rumus/sistem koordinat yang digunakan;
-   tinggi dan lebar ruang kosong yang tersedia;
-   bounding box area kandidat;
-   dimensi asli PNG dan rasio aspeknya;
-   dimensi PNG setelah disesuaikan;
-   koordinat akhir gambar;
-   hasil pemeriksaan overlap dengan tanggal, nama, penanda, dan batas
    halaman;
-   status penyisipan atau alasan gagal.

Hindari hanya mencatat pesan umum seperti `ruang aman hanya 0.0 pt`. Log
harus menjelaskan dua objek yang membatasi ruang, koordinat
masing-masing, dan perhitungan yang menghasilkan nilai tersebut.

## 10. Validasi hasil

1.  Bangun hasil pada file sementara sesuai mekanisme aman di
    `01-sign.md` dan `02-sign.md`.
2.  Pastikan PDF hasil dapat dibuka dan jumlah halaman tetap sama dengan
    sumber.
3.  Pastikan tanda tangan berada pada halaman dan area dokter yang
    benar.
4.  Pastikan tanggal, nama dokter, dan penanda tetap terlihat serta
    tidak tertutup.
5.  Periksa transparansi, proporsi, dan keterbacaan tanda tangan.
6.  Gunakan render halaman untuk pemeriksaan visual jika tooling proyek
    memungkinkan.
7.  Jangan mengganti output final jika validasi gagal.
8.  Jangan mengubah PDF atau PNG sumber.
9.  Pastikan eksekusi ulang tidak menambahkan tanda tangan yang sama
    berulang kali.

## 11. Kriteria penerimaan

Implementasi memenuhi instruksi jika:

-   koordinat nama dokter menggunakan hasil deteksi aktual;
-   blok tanggal/teks di atas nama ditemukan secara dinamis;
-   ruang kosong dihitung di antara blok atas dan nama dokter;
-   area kandidat tidak menggunakan ruang antara nama dan penanda
    sebagai asumsi utama;
-   ukuran PNG disesuaikan secara proporsional dengan ruang yang
    tersedia;
-   transparansi PNG tetap terjaga;
-   gambar tidak menutupi tanggal, nama dokter, penanda, atau isi
    penting;
-   ruang yang tidak cukup menyebabkan penyisipan dilewati dengan alasan
    terperinci;
-   variasi layout dan posisi pada PDF yang berbeda ditangani
    berdasarkan koordinat aktual;
-   tidak ada nama dokter, teks tanggal, ukuran gambar, nomor halaman,
    atau koordinat contoh yang di-hardcode;
-   aturan keamanan, output, dan pencegahan duplikasi dari dokumen
    sebelumnya tetap dipatuhi.

## 12. Contoh hanya ilustrasi

Nama `dr. Ragil Adi Sampurna, Sp. N` hanya contoh. Implementasi wajib
menggunakan nama dokter yang terdeteksi dari PDF yang sedang diproses.
Jangan hardcode nama tersebut, nama dokter lain, format tanggal, atau
koordinat dari satu PDF tertentu.

## 13. Batasan perubahan dan laporan implementasi

-   Fokuskan perubahan pada deteksi blok di atas nama, perhitungan area
    kosong, penyesuaian ukuran PNG, dan validasi overlap.
-   Pertahankan fungsi deteksi dokter serta pencocokan PNG yang sudah
    berhasil.
-   Jangan menghapus file atau folder apa pun.
-   Setelah implementasi, laporkan fungsi yang diperbarui, rumus dan
    sistem koordinat, cara memilih blok atas, dimensi ruang dan PNG,
    pemeriksaan overlap, hasil pengujian yang benar-benar dijalankan,
    serta kasus yang masih perlu pemeriksaan manual.
