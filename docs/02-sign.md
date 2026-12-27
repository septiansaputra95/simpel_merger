# 02-sign --- Instruksi Pengembangan SIMPEL MERGER SIGN

Dokumen ini melanjutkan `01-sign.md`. Baca kedua dokumen sebelum
implementasi. Semua aturan lama yang tidak bertentangan tetap berlaku;
instruksi ini menambahkan proses deteksi dokter dan penyisipan tanda
tangan PNG.

## 1. Target

-   Buat file program baru `simpel_merger_sign.py` di root proyek.
-   Aplikasi: **SIMPEL MERGER SIGN**.
-   Tujuan: menambahkan gambar tanda tangan dokter dari PNG ke PDF
    berdasarkan nama dokter yang terdeteksi di dalam dokumen.

## 2. Library dan struktur program

1.  Import library yang diperlukan untuk membaca, mengekstrak
    teks/koordinat, dan mengedit PDF; membaca PNG termasuk transparansi;
    pencocokan nama; path; serta logging.
2.  Periksa library dan pola kode yang sudah ada sebelum menambah
    dependensi. Gunakan library yang tersedia jika mencukupi.
3.  Jika menambah dependensi, catat nama paket dan perintah instalasinya
    dalam laporan.
4.  Tentukan root proyek dari lokasi `simpel_merger_sign.py`, bukan dari
    current working directory.

## 3. Pemindaian dan array PDF target

1.  Scan file PDF yang berada langsung di root yang sama dengan
    `simpel_merger_sign.py`. Jangan scan subfolder secara rekursif,
    kecuali diwajibkan `01-sign.md`.
2.  Pilih hanya file PDF dengan nama yang diawali `0174`. Pengenalan
    ekstensi `.pdf` harus case-insensitive.
3.  Masukkan semua path lengkap file yang memenuhi kriteria ke
    array/list bernama misalnya `target_pdf_files`.
4.  Urutkan array secara deterministik berdasarkan nama file ascending,
    case-insensitive.
5.  Proses satu per satu berdasarkan index array tersebut. Log index,
    jumlah total, dan nama file.
6.  Jika satu PDF gagal diproses, lanjutkan ke PDF berikutnya selama
    aman.

## 4. Deteksi penanda dan nama dokter

Untuk setiap PDF target:

1.  Periksa seluruh halaman PDF.
2.  Cari penanda `Tanda Tangan & Nama Jelas Dokter`. Normalisasi spasi,
    line break, dan kapitalisasi untuk toleransi format.
3.  Pada halaman yang sama, periksa blok teks tepat di atas penanda
    tersebut.
4.  Identifikasi nama dokter yang diawali `dr` atau `dr.`. Nama dapat
    mencakup gelar spesialis atau singkatan setelah nama.
5.  Gunakan urutan teks dan koordinat aktual untuk mengaitkan nama
    dokter dengan penanda. Jangan hanya mengambil sembarang teks yang
    diawali `dr`.
6.  Jangan mengasumsikan nama selalu satu baris atau penanda selalu
    berada di halaman/koordinat yang sama.
7.  Jika terdapat beberapa blok tanda tangan dalam satu PDF, deteksi dan
    proses setiap blok secara terpisah.
8.  Simpan hasil deteksi ke array/list, misalnya `detected_doctors`,
    yang memuat nama dokter, nomor halaman, dan koordinat area terkait.
9.  Jika nama tidak dapat diidentifikasi secara meyakinkan, jangan
    menebak. Catat halaman dan alasannya.

## 5. Pencarian PNG di folder sign

1.  Cari file PNG pada folder `sign` yang berada di root proyek, sejajar
    dengan `simpel_merger_sign.py`.
2.  Cocokkan nama dokter hasil ekstraksi dengan nama file PNG secara
    toleran. Nama file PNG menjadi identitas tanda tangan dokter.
3.  Terapkan normalisasi huruf besar/kecil, spasi berulang, titik pada
    `dr.`, tanda baca, dan variasi singkatan/gelar yang relevan.
4.  Gunakan pencocokan mirip `LIKE`/substring atau fuzzy matching dengan
    skor dan ambang kecocokan yang jelas. Jangan memilih hanya
    berdasarkan substring pendek yang dapat mencocokkan dokter berbeda.
5.  Utamakan nama inti dokter. Contoh ilustrasi: teks PDF
    `dr. Ragil Adi Sampurna, Sp. N` dapat cocok dengan file
    `dr. Ragil Adi Sampurna.PNG` meskipun gelar tidak tercantum pada
    nama file.
6.  Nama tersebut hanya contoh. Jangan hardcode nama dokter, gelar, atau
    nama file.
7.  Jika beberapa PNG memiliki skor yang sama atau hasilnya ambigu,
    jangan pilih secara acak. Lewati area tersebut dan log semua
    kandidat.
8.  Jika PNG tidak ditemukan atau tidak valid, catat nama dokter dan
    lanjutkan proses area/PDF lain.

## 6. Penyisipan tanda tangan

1.  Sisipkan PNG yang cocok pada area tanda tangan untuk dokter yang
    bersangkutan, berdasarkan koordinat halaman aktual dan hubungan
    posisi dengan blok penanda/nama dokter.
2.  Jangan memakai nomor halaman atau koordinat tetap yang di-hardcode
    untuk semua PDF.
3.  Jangan menutupi nama dokter, penanda, isi medis, atau elemen penting
    lainnya.
4.  Pertahankan rasio aspek PNG dan transparansinya. Ukuran harus
    proporsional dengan ruang tanda tangan yang tersedia.
5.  Jika lokasi/ruang tanda tangan tidak dapat ditentukan dengan aman,
    jangan menyisipkan secara spekulatif. Catat agar dapat diperiksa
    manual.
6.  Pastikan tanda tangan tidak tertukar antar dokter.

## 7. Keamanan file dan idempotensi

1.  Jangan menghapus file atau folder apa pun.
2.  Jangan mengubah PDF sumber atau PNG sumber secara langsung.
3.  Buat hasil melalui file sementara, lalu validasi bahwa PDF dapat
    dibuka dan seluruh halaman tetap utuh.
4.  Ikuti aturan penamaan/output pada `01-sign.md`. Jika belum
    ditentukan, jangan menimpa sumber; gunakan nama output baru yang
    konsisten dan laporkan polanya.
5.  Jika proses atau validasi gagal, pertahankan sumber dan output final
    sebelumnya.
6.  Cegah tanda tangan yang sama ditambahkan berulang kali saat program
    dijalankan ulang. Jangan menjadikan output hasil sebelumnya sebagai
    sumber baru jika menyebabkan duplikasi.
7.  Gunakan path lengkap untuk semua file.

## 8. Logging

Gunakan logger yang sudah ada jika tersedia. Catat root proyek, daftar
dan jumlah PDF target, urutan array, file/index yang diproses, halaman
penanda ditemukan, nama dokter terdeteksi, kandidat dan skor PNG, PNG
terpilih, hasil penyisipan, file yang dilewati beserta alasan, serta
hasil validasi/output. Jangan membuat konfigurasi logger ganda.

## 9. Pengujian dan kriteria penerimaan

Uji dengan salinan/fixture, bukan dengan merusak file sumber. Verifikasi
bahwa:

-   Hanya PDF root yang diawali `0174` masuk array dan urutannya
    deterministik.
-   Pemrosesan mengikuti index array.
-   Penanda dikenali dengan variasi spasi/case yang wajar.
-   Nama dokter diambil dari area yang benar di atas penanda pada
    halaman yang sama.
-   Beberapa blok tanda tangan dalam satu PDF dapat diproses tanpa
    tertukar.
-   Nama dengan gelar dapat cocok dengan PNG bernama berdasarkan nama
    inti.
-   Variasi titik, spasi, kapitalisasi, dan singkatan ditangani tanpa
    salah memilih dokter.
-   Kandidat PNG ambigu tidak dipilih sembarangan.
-   PNG transparan tampil benar, proporsional, dan tidak menutupi teks
    penting.
-   PDF tanpa penanda/nama/PNG ditangani aman.
-   Kegagalan satu PDF tidak menghentikan PDF berikutnya.
-   File sumber tetap utuh dan eksekusi ulang tidak menggandakan tanda
    tangan.

## 10. Batasan perubahan

-   Buat `simpel_merger_sign.py` berdasarkan dokumen ini dan
    `01-sign.md`.
-   Jangan menghapus file/folder.
-   Jangan hardcode nama dokter, nama PNG, nama PDF contoh, nomor
    halaman, atau koordinat yang berlaku untuk semua dokumen.
-   Jangan mengasumsikan semua PDF memiliki tata letak identik.
-   Jangan mengubah aturan lama yang tidak berkaitan dengan fitur ini.
-   Jika deteksi nama atau posisi tidak dapat dilakukan secara andal,
    laporkan keterbatasannya dan jangan mengubah dokumen secara
    spekulatif.

## 11. Laporan implementasi

Setelah selesai, laporkan file/fungsi yang dibuat, library dan
dependensinya, cara scan dan sort PDF, metode deteksi penanda/nama,
aturan pencocokan PNG dan penanganan ambiguitas, cara menentukan
posisi/ukuran tanda tangan, mekanisme output aman/idempotensi, serta
pengujian yang benar-benar dijalankan dan hal yang masih perlu
pemeriksaan manual.
