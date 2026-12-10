# SIMPEL MERGER --- UPDATE 03

## Aplikasi

**SIMPEL MERGER**

## Tujuan

Melanjutkan aturan pada `02-merged.md` dan memperbarui file
`simpel_merger.py` sesuai ketentuan di bawah ini.

**PENTING:** - Jangan membuat ulang seluruh aplikasi jika tidak
diperlukan. - Periksa struktur dan fungsi yang sudah ada di
`simpel_merger.py` terlebih dahulu. - Pertahankan fungsi yang masih
relevan dan lakukan perubahan seminimal mungkin. - Jangan menghapus file
atau folder apa pun. - Jangan menghapus, mengubah, atau menimpa file
sumber PDF maupun gambar. - Jangan hardcode nama folder pasien atau nama
file output. Semua harus dinamis.

------------------------------------------------------------------------

## 1. Format akhir dokumen

Urutan dokumen utama harus mengikuti format berikut:

1.  Surat Eligibilitas Peserta (SEP)
2.  Surat Permintaan Rawat Inap
3.  Triage
4.  Ringkasan Pasien Pulang
5.  Semua dokumen penunjang:
    -   Radiologi
    -   Laboratorium
    -   CTG
    -   EKG
    -   Laporan hasil operasi
    -   Laporan kebidanan
    -   Dokumen gambar/foto lain yang relevan
6.  Billing pasien

Tetap pertahankan aturan pengurutan dokumen yang sudah ada di
`02-merged.md`, kecuali jika secara khusus diperbarui oleh instruksi
pada dokumen ini.

------------------------------------------------------------------------

## 2. Saat membaca folder pasien, lewati folder tertentu

Ketika aplikasi membaca seluruh folder di direktori root, jangan proses
folder berikut:

-   `__pycache__`
-   `docs`
-   `venv`

Ketentuan: - Pengecualian hanya berlaku untuk folder dengan nama
tersebut pada proses penemuan folder pasien. - Jangan menghapus
folder-folder tersebut. - Jangan mengubah isi folder tersebut. - Folder
pasien lainnya tetap ditemukan dan diproses secara dinamis. - Pastikan
hanya direktori yang benar-benar merupakan folder pasien yang diproses.

------------------------------------------------------------------------

## 3. Jika `2.pdf` tidak ditemukan

Untuk setiap folder pasien:

1.  Periksa apakah file `2.pdf` tersedia.
2.  Jika `2.pdf` tidak ditemukan, **lewati proses folder pasien
    tersebut**.
3.  Catat informasi bahwa folder dilewati karena `2.pdf` tidak
    ditemukan.
4.  Lanjutkan proses ke folder pasien berikutnya.
5.  Jika `2.pdf` tidak ditemukan, jangan mencari atau memproses halaman
    Triage pada folder tersebut.

Jangan menghentikan seluruh aplikasi hanya karena satu folder tidak
memiliki `2.pdf`.

------------------------------------------------------------------------

## 4. Rename file gambar sebelum konversi

Sebelum mengonversi gambar menjadi PDF, periksa semua file gambar pada
setiap folder pasien.

Ekstensi gambar yang diproses: - `.jpg` - `.jpeg` - `.png`

Ketentuan penamaan:

1.  Periksa apakah nama file sudah diawali dengan prefix `4.`.
2.  Jika belum, tambahkan prefix `4.` di depan nama file.
3.  Jika sudah diawali `4.`, jangan tambahkan prefix lagi.
4.  Rename hanya file gambar, bukan file PDF atau file lainnya.

Contoh:

  Nama awal               Nama setelah rename
  ----------------------- -----------------------------
  `kronologi.jpg`         `4. kronologi.jpg`
  `radiologi.png`         `4. radiologi.png`
  `4. laboratorium.jpg`   Tetap `4. laboratorium.jpg`
  `4. CTG.png`            Tetap `4. CTG.png`

**Catatan:** `kronologi.jpg` hanya contoh nama file. Nama file
sebenarnya harus diproses secara dinamis.

### Pencegahan konflik nama

-   Sebelum rename, periksa apakah nama tujuan sudah digunakan.
-   Jangan menimpa file yang sudah ada.
-   Jika terjadi konflik nama, catat sebagai error dan lanjutkan sesuai
    mekanisme error handling aplikasi.
-   Jangan melakukan rename berulang sehingga prefix `4.` menjadi ganda,
    misalnya `4. 4. kronologi.jpg`.

------------------------------------------------------------------------

## 5. Konversi seluruh gambar menjadi PDF

Setelah seluruh file gambar selesai diperiksa dan proses rename selesai:

1.  Konversi semua file `.jpg`, `.jpeg`, dan `.png` pada folder pasien
    menjadi PDF.
2.  Nama PDF harus mempertahankan nama dasar file gambar.
3.  Simpan PDF pada folder pasien yang sama.
4.  Jangan menghapus file gambar asli.
5.  Pastikan urutan halaman dan orientasi gambar tetap benar.
6.  Jika PDF hasil konversi sudah tersedia, jangan menimpanya secara
    sembarangan. Validasi apakah PDF tersebut merupakan hasil konversi
    yang sesuai; jika tidak dapat dipastikan, catat konflik dan jangan
    overwrite.
7.  Kegagalan konversi satu gambar tidak boleh menghentikan pemrosesan
    folder pasien lainnya.

Contoh:

  File gambar              Hasil PDF
  ------------------------ -----------------------
  `4. kronologi.jpg`       `4. kronologi.pdf`
  `4. radiologi.png`       `4. radiologi.pdf`
  `4. laboratorium.jpeg`   `4. laboratorium.pdf`

Nama-nama tersebut hanya contoh. Implementasi wajib dinamis.

------------------------------------------------------------------------

## 6. Merge seluruh PDF dengan nama berawalan `4`

Setelah konversi gambar selesai:

1.  Temukan seluruh file PDF pada folder pasien yang nama filenya
    diawali angka `4`.
2.  Gunakan file-file tersebut sebagai dokumen penunjang.
3.  Urutkan file secara konsisten berdasarkan nama file secara
    ascending/alphabetical agar hasil merge deterministik.
4.  Pertahankan urutan halaman di dalam masing-masing PDF.
5.  Gabungkan seluruh halaman dari PDF tersebut ke PDF utama pasien.
6.  Letakkan seluruh halaman dokumen penunjang tersebut **tepat sebelum
    halaman yang mengandung teks `DETAIL TAGIHAN INPATIENT`**.
7.  Jangan memasukkan halaman billing ke bagian dokumen penunjang.
8.  Jangan menggabungkan PDF utama hasil proses sebelumnya sebagai
    sumber tambahan.
9.  Jangan memasukkan `345.pdf`, `2.pdf`, atau file PDF lain yang tidak
    memenuhi kriteria nama berawalan `4` ke kelompok dokumen penunjang
    ini, kecuali memang sudah ditentukan oleh aturan lama di
    `02-merged.md`.

### Ketentuan pencarian halaman billing

-   Cari teks `DETAIL TAGIHAN INPATIENT` pada PDF utama hasil penyusunan
    dokumen.
-   Gunakan pencarian teks yang sudah tersedia pada aplikasi.
-   Jika halaman tersebut tidak ditemukan, jangan menebak posisi
    penyisipan.
-   Catat error/informasi bahwa titik penyisipan dokumen penunjang tidak
    ditemukan.
-   Jangan menghasilkan output final yang urutannya tidak sesuai tanpa
    memberikan status yang jelas.

------------------------------------------------------------------------

## 7. Nama file output harus dinamis

PDF utama menggunakan nama berdasarkan nama folder pasien.

Contoh:

Folder pasien: `0174R0141126V000949/`

Nama PDF utama: `0174R0141126V000949.pdf`

**PENTING:** `0174R0141126V000949.pdf` hanya contoh. Jangan hardcode
nama tersebut. Ambil nama output dari nama folder pasien yang sedang
diproses.

Simpan hasil akhir sesuai mekanisme output yang sudah ada pada aplikasi.
Jika ketentuan sebelumnya mengharuskan output berada di folder pasien
dan direktori root, pertahankan kedua lokasi tersebut.

------------------------------------------------------------------------

## 8. Keamanan file dan proses ulang

-   Jangan menghapus file sumber apa pun.
-   Jangan menghapus `345.pdf`, `2.pdf`, JPG, JPEG, atau PNG.
-   Jangan menimpa PDF sumber.
-   Jangan menjadikan PDF output dari proses sebelumnya sebagai input
    merger berikutnya.
-   Hindari penggandaan halaman saat aplikasi dijalankan ulang.
-   Gunakan file sementara untuk proses merge.
-   Validasi PDF sementara sebelum mengganti atau menyalin ke lokasi
    output.
-   Jika validasi gagal, pertahankan output sebelumnya dan catat error.
-   Proses setiap folder pasien secara independen; jika satu folder
    gagal, lanjutkan ke folder berikutnya.

------------------------------------------------------------------------

## 9. Logging dan validasi

Tambahkan atau pertahankan logging untuk mencatat:

-   Folder pasien yang sedang diproses.
-   Folder yang dilewati karena termasuk `__pycache__`, `docs`, atau
    `venv`.
-   Folder pasien yang dilewati karena `2.pdf` tidak ditemukan.
-   File gambar yang di-rename.
-   File gambar yang berhasil atau gagal dikonversi.
-   Daftar PDF berawalan `4` yang ditemukan dan digabungkan.
-   Halaman tempat `DETAIL TAGIHAN INPATIENT` ditemukan.
-   Status merge dan validasi output.
-   Error pada masing-masing folder.

Pastikan log cukup jelas untuk mengetahui penyebab kegagalan tanpa harus
menghentikan seluruh proses.

------------------------------------------------------------------------

## 10. Instruksi implementasi untuk Codex

Lakukan perubahan pada file **`simpel_merger.py`** berdasarkan instruksi
ini dan aturan sebelumnya di **`02-merged.md`**.

Sebelum mengubah kode:

1.  Baca seluruh isi `02-merged.md`.
2.  Baca seluruh isi `simpel_merger.py`.
3.  Petakan fungsi yang sudah ada dan alur prosesnya.
4.  Identifikasi bagian yang perlu diperbarui agar tidak membuat fungsi
    duplikat.
5.  Pastikan aturan lama yang tidak bertentangan tetap dipertahankan.

Setelah perubahan:

1.  Tampilkan ringkasan perubahan.
2.  Jelaskan fungsi yang diubah atau ditambahkan.
3.  Jelaskan bagaimana aplikasi menangani folder tanpa `2.pdf`.
4.  Jelaskan bagaimana prefix `4.` diterapkan tanpa rename berulang.
5.  Jelaskan bagaimana PDF berawalan `4` disisipkan sebelum
    `DETAIL TAGIHAN INPATIENT`.
6.  Jalankan pemeriksaan sintaks dan pengujian yang memungkinkan.
7.  Jangan menghapus file apa pun.
8.  Jika ada aturan lama yang bertentangan dengan instruksi ini,
    jelaskan konflik tersebut dan prioritaskan instruksi terbaru pada
    dokumen ini.

**Jangan mengasumsikan nama file contoh sebagai nama file tetap. Semua
nama file dan folder pasien harus diproses secara dinamis.**
