# SIMPEL MERGER --- UPDATE 05

## Aplikasi

**SIMPEL MERGER**

## Tujuan

Melanjutkan aturan pada `04-merged.md` dan memperbarui implementasi
`simpel_merger.py`. Dokumen ini menjadi acuan terbaru untuk bagian yang
diperbarui. Aturan sebelumnya yang tidak bertentangan tetap berlaku.

**PENTING** - Jangan menulis ulang seluruh aplikasi jika tidak
diperlukan. - Baca kode dan dokumentasi sebelumnya sebelum mengubah
kode. - Pertahankan fungsi yang masih relevan. - Jangan menghapus
file/folder atau mengubah file sumber. - Jangan hardcode nama folder
pasien maupun nama file contoh.

## 1. Scan folder dan pengecualian

Saat membaca direktori root: 1. Temukan seluruh subfolder secara
dinamis. 2. Skip folder dengan nama persis `__pycache__`, `docs`, dan
`venv`. 3. Jangan menghapus atau mengubah folder yang di-skip. 4. Hanya
folder yang lolos pengecualian yang masuk ke proses berikutnya.

## 2. Kumpulkan folder ke dalam array/list

1.  Simpan seluruh path folder pasien yang lolos pengecualian ke dalam
    satu array/list, misalnya `patient_folders`.
2.  Lakukan proses pemindaian terlebih dahulu, kemudian iterasi
    array/list tersebut untuk memproses folder.
3.  Simpan path lengkap setiap folder agar operasi file selalu mengarah
    ke direktori pasien yang benar.
4.  Urutkan array/list secara konsisten berdasarkan nama folder
    (ascending) agar urutan pemrosesan deterministik.
5.  Jangan memasukkan `__pycache__`, `docs`, atau `venv` ke dalam
    array/list.

Contoh konsep (bukan kode wajib):

``` python
patient_folders = []

# Scan root directory.
# Skip excluded directory names.
# Append eligible patient directory paths.

for patient_folder in patient_folders:
    # Process this patient directory.
    pass
```

## 3. Masuk ke direktori pasien

Untuk setiap folder di dalam array/list: - Proses file menggunakan path
lengkap yang berasal dari folder tersebut. - Jangan mengandalkan current
working directory global jika berisiko membaca file dari folder yang
salah. - Setelah satu folder selesai atau gagal, lanjutkan ke folder
berikutnya. - Error satu folder tidak boleh menghentikan seluruh proses.

## 4. Copy `345.pdf` dan beri nama dinamis

Pada setiap folder pasien: 1. Cari file sumber `345.pdf`. 2. Jika
ditemukan, copy file tersebut ke folder pasien yang sama sebagai PDF
kerja/utama. 3. Nama PDF hasil copy ditentukan dari bagian nama folder
sebelum spasi pertama. 4. Jika nama folder tidak mengandung spasi,
gunakan seluruh nama folder sebagai nama dasar. 5. Tambahkan ekstensi
`.pdf`.

Contoh: - Nama folder: `0174R0141126V004030 felicia arzetti` - Nama PDF
hasil copy: `0174R0141126V004030.pdf`

**Nama folder dan nama file di atas hanya contoh.** Implementasi wajib
dinamis dan tidak boleh meng-hardcode MRN atau nama pasien tersebut.

Ketentuan keamanan: - Jangan rename atau mengubah file sumber
`345.pdf`. - Jangan menimpa PDF kerja/output yang sudah ada secara
sembarangan. - Gunakan mekanisme file sementara dan validasi sebelum
mengganti output. - Jika `345.pdf` tidak ditemukan, catat status/error
folder tersebut. Jangan membuat PDF palsu atau mengambil sumber dari
folder lain.

## 5. Lanjutkan aturan merger dari 04-merged.md

Setelah PDF kerja utama dibuat, lanjutkan seluruh aturan merger pada
`04-merged.md` dan aturan terdahulu yang tidak bertentangan. Minimal
pastikan aturan berikut tetap berlaku:

### Urutan dokumen akhir

1.  Surat Eligibilitas Peserta (SEP)
2.  Surat Permintaan Rawat Inap
3.  Triage
4.  Ringkasan Pasien Pulang
5.  Semua penunjang: Radiologi, Laboratorium, CTG, EKG, laporan hasil
    operasi, laporan kebidanan, dan dokumen relevan lainnya
6.  Billing pasien

### File PDF bernama dasar `2`

-   Cari PDF dengan nama dasar (stem) tepat `2`.
-   Jika ditemukan, sisipkan seluruh halamannya sebelum halaman yang
    mengandung `RINGKASAN PASIEN PULANG`.
-   Jika tidak ditemukan, jangan skip folder. Catat di log dan lanjutkan
    proses lainnya.
-   Jika file tidak tersedia, jangan memaksakan deteksi Triage dari file
    tersebut.
-   Hindari penggabungan ganda saat script dijalankan ulang.

### File gambar

-   Proses seluruh JPG, JPEG, dan PNG.
-   Jika nama gambar belum diawali `4.`, tambahkan prefix tersebut.
-   Jika sudah diawali `4.`, jangan rename lagi.
-   Jangan menimpa nama tujuan yang sudah ada.
-   Konversi gambar menjadi PDF dengan nama dasar yang sama.
-   Jangan menghapus gambar asli.

### PDF penunjang berawalan `4`

-   Temukan seluruh PDF yang nama filenya diawali angka `4`.
-   Urutkan nama file secara ascending/alphabetical.
-   Gabungkan seluruh halaman dan sisipkan tepat sebelum halaman yang
    mengandung `DETAIL TAGIHAN INPATIENT`.
-   Jangan masukkan PDF utama hasil proses sebelumnya, `345.pdf`, atau
    PDF bernama dasar `2` sebagai sumber penunjang.
-   Jika teks penanda tidak ditemukan, jangan menebak posisi. Catat
    error dan pertahankan output sebelumnya jika validasi gagal.

## 6. Stopwatch dan durasi eksekusi

Saat `simpel_merger.py` mulai dijalankan: 1. Mulai stopwatch sedini
mungkin pada entry point aplikasi, sebelum scan folder dan proses
merger. 2. Gunakan penghitung waktu monotonic, misalnya
`time.perf_counter()`. 3. Ukur total durasi hingga seluruh proses
selesai. 4. Catat durasi ke file log aplikasi dalam satuan detik. 5.
Durasi harus mencakup inisialisasi yang relevan, scan direktori, dan
pemrosesan seluruh folder pasien.

Contoh format log:

``` text
2026-12-10 16:10:00 | INFO | SIMPEL MERGER started
2026-12-10 16:10:01 | INFO | Patient folders discovered: 25
2026-12-10 16:10:18 | INFO | SIMPEL MERGER finished | Total execution time: 18.42 seconds
```

Ketentuan: - Catat total durasi satu kali pada akhir proses normal. -
Gunakan `try/finally` atau struktur setara agar durasi tetap tercatat
jika terjadi exception fatal. - Jika exception fatal perlu diteruskan,
jangan menelannya hanya demi mencatat durasi. - Gunakan konfigurasi
logging yang sudah ada; jangan membuat sistem logging duplikat. - Jangan
menghapus atau menimpa log lama secara tidak perlu.

## 7. Alur proses yang diharapkan

1.  Mulai stopwatch.
2.  Inisialisasi logging.
3.  Tentukan root directory.
4.  Scan subfolder dan skip `__pycache__`, `docs`, serta `venv`.
5.  Simpan seluruh folder pasien yang lolos ke array/list.
6.  Catat jumlah folder yang ditemukan.
7.  Iterasi array/list satu per satu.
8.  Masuk ke path folder pasien yang sedang diproses.
9.  Cari `345.pdf`, lalu copy sebagai PDF utama dengan nama dinamis
    berdasarkan bagian awal nama folder.
10. Jalankan seluruh aturan merger dari `04-merged.md`.
11. Validasi dan simpan hasil secara aman.
12. Jika satu folder gagal, catat error dan lanjutkan folder berikutnya.
13. Setelah seluruh proses selesai, catat total durasi eksekusi dalam
    detik.

## 8. Keamanan dan konsistensi

-   Jangan menghapus file atau folder apa pun.
-   Jangan menghapus atau mengubah `345.pdf`, PDF bernama dasar `2`,
    JPG, JPEG, atau PNG sumber.
-   Jangan membaca output lama sebagai sumber merger baru.
-   Hindari duplikasi halaman saat script dijalankan ulang.
-   Gunakan file sementara untuk menyusun PDF.
-   Validasi file sementara sebelum mengganti atau menyalin output
    final.
-   Jika validasi gagal, pertahankan output sebelumnya.
-   Proses setiap folder secara independen.
-   Pastikan seluruh operasi file menggunakan path folder pasien yang
    benar.

## 9. Instruksi implementasi untuk Codex

Lakukan perubahan pada `simpel_merger.py`.

Sebelum mengubah kode: 1. Baca `01-merged.md`, `02-merged.md`,
`03-merged.md`, `04-merged.md`, dan `simpel_merger.py` jika tersedia. 2.
Pahami alur program saat ini. 3. Petakan fungsi scan folder, pemrosesan
pasien, copy PDF, konversi gambar, merger, logging, dan penyimpanan
output. 4. Perbarui fungsi yang ada jika memungkinkan; hindari fungsi
duplikat. 5. Pertahankan aturan lama yang tidak bertentangan.

Setelah perubahan: 1. Tampilkan ringkasan perubahan dan fungsi yang
diubah/ditambahkan. 2. Jelaskan bagaimana folder pasien dikumpulkan ke
array/list. 3. Jelaskan pembentukan nama PDF hasil copy `345.pdf` dari
nama folder. 4. Jelaskan bahwa seluruh aturan merger sebelumnya tetap
berjalan. 5. Jelaskan bagaimana stopwatch mengukur dan mencatat durasi.
6. Jalankan pemeriksaan sintaks dan pengujian yang memungkinkan. 7.
Jangan menghapus file/folder apa pun. 8. Jangan hardcode nama folder
atau nama file contoh.

**Prioritas:** `05-merged.md` memperbarui penemuan folder, pengumpulan
folder ke array/list, penamaan PDF hasil copy `345.pdf`, dan pencatatan
durasi eksekusi. Seluruh aturan merger pada `04-merged.md` tetap berlaku
selama tidak bertentangan.
