# SIMPEL MERGER RWJ

## 1. Informasi Aplikasi

**Nama Aplikasi:** SIMPEL MERGER RWJ

**Tujuan:**

Aplikasi untuk melakukan penggabungan (merger) beberapa dokumen PDF dan gambar menjadi satu file PDF dengan urutan halaman yang telah ditentukan.

Aplikasi membaca seluruh folder di dalam root directory, memproses setiap folder secara berurutan, kemudian menghasilkan satu file PDF untuk setiap folder pasien.

## 2. Fitur Utama

Aplikasi harus dapat melakukan merger dokumen berdasarkan urutan berikut:

1. Surat Eligibilitas Peserta (SEP).
2. Surat Kontrol.
3. Ringkasan Rawat Jalan.
4. Dokumen Penunjang:
   - Laboratorium.
   - Radiologi.
   - Terapi.
   - Fisioterapi.
   - USG.
5. Billing Pasien.

## 3. Struktur Project

Buat aplikasi menggunakan Python dengan struktur direktori berikut:

```text
SIMPEL_MERGER_RWJ/
│
├── venv/
│
├── simpel_merger_rwj.py
│
├── rwj-01-merged.md
│
├── requirements.txt
│
├── 0174R0141126V000949/
│   ├── 1. SEP.pdf
│   ├── 2. Surat Kontrol.pdf
│   ├── 3. Ringkasan.pdf
│   ├── kronologi.jpg
│   ├── hasil_lab.pdf
│   ├── radiologi.pdf
│   └── billing.pdf
│
└── 0174R0141126V000949.pdf
```

**Catatan:**
- `venv` merupakan virtual environment dan harus berada di dalam root project.
- `simpel_merger_rwj.py` merupakan file utama aplikasi.
- Folder pasien memiliki nama dinamis, tidak boleh menggunakan nama contoh secara hardcode.
- Hasil merger disimpan di root directory.

## 4. Persiapan Environment

1. Buat file `simpel_merger_rwj.py`.
2. Buat virtual environment dengan nama `venv` di dalam root project.
3. Seluruh dependency Python harus diinstal melalui virtual environment.
4. Buat `requirements.txt` untuk mencatat dependency aplikasi.

Gunakan perintah:

```bash
python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

## 5. Alur Proses Aplikasi

### STEP 1 - Membaca Root Directory

Aplikasi harus membaca seluruh folder yang berada di dalam root directory.

Ketentuan:
- Abaikan folder `venv`.
- Abaikan file hasil merger `.pdf` yang berada di root.
- Hanya proses folder yang merupakan direktori pasien.
- Nama folder harus bersifat dinamis.

### STEP 2 - Mengurutkan Folder

Simpan seluruh nama folder pasien ke dalam sebuah array.

Contoh:

```python
folder_list = [
    "0174R0141126V000949",
    "0174R0141126V000950",
    "0174R0141126V000951"
]
```

Folder harus diurutkan secara konsisten berdasarkan nama folder.

Aplikasi kemudian memproses folder berdasarkan indeks array.

### STEP 3 - Masuk ke Folder Pertama

Ambil folder dengan indeks pertama:

```python
current_folder = folder_list[0]
```

Masuk ke folder tersebut dan baca seluruh file yang tersedia.

Setelah proses folder pertama selesai, lanjutkan ke folder berikutnya sampai seluruh folder pasien selesai diproses.

### STEP 4 - Rename File JPG dan PNG

Periksa seluruh file dengan ekstensi:
- `.jpg`
- `.jpeg`
- `.png`

Untuk setiap file gambar, periksa apakah nama file sudah memiliki awalan `4.`.

Ketentuan:

Jika nama file belum memiliki awalan `4.`, tambahkan awalan tersebut.

Contoh:

```text
kronologi.jpg
```

Menjadi:

```text
4. kronologi.jpg
```

Contoh lainnya:

```text
hasil_lab.png
```

Menjadi:

```text
4. hasil_lab.png
```

Jika nama file sudah memiliki awalan `4.`, jangan melakukan rename kembali.

Pastikan proses rename tidak menyebabkan file tertimpa atau hilang.

### STEP 5 - Convert JPG dan PNG Menjadi PDF

Seluruh file gambar dengan ekstensi JPG, JPEG, dan PNG harus dikonversi menjadi PDF.

Ketentuan:
- Pertahankan nama file asli.
- Hanya ubah ekstensi menjadi `.pdf`.
- File PDF hasil konversi disimpan di folder pasien yang sama.
- Orientasi gambar harus dipertahankan.
- Rasio gambar tidak boleh berubah.
- Jangan menghapus file gambar asli.

Contoh:

```text
4. kronologi.jpg
```

Menjadi:

```text
4. kronologi.pdf
```

### STEP 6 - Membuat File PDF Utama

Ambil seluruh file PDF yang memiliki awalan `1` dari folder pasien.

Gunakan file tersebut sebagai sumber dokumen awal.

Buat salinan file dengan nama sesuai nama folder pasien.

Contoh:

Folder:

```text
0174R0141126V000949/
```

File sumber:

```text
1. SEP.pdf
```

Salinan:

```text
0174R0141126V000949.pdf
```

File utama ini akan menjadi dokumen hasil merger.

**Penting:** Nama file harus diambil secara dinamis dari nama folder. Jangan menggunakan nama contoh secara hardcode.

### STEP 7 - Menentukan Halaman Surat Eligibilitas Peserta

Cari halaman yang mengandung kata kunci:

```text
SURAT ELIGIBILTAS PESERTA
```

Halaman tersebut harus ditempatkan pada:

**HALAMAN 1**

Gunakan pencarian teks pada isi halaman PDF, bukan hanya berdasarkan nama file.

Jika teks tidak dapat ditemukan melalui ekstraksi PDF, gunakan OCR sebagai mekanisme alternatif.

### STEP 8 - Menentukan Halaman Surat Kontrol

Cari halaman yang mengandung kata kunci:

```text
SURAT KONTROL
```

Halaman tersebut harus ditempatkan pada:

**HALAMAN 2**

Ketentuan:
- Jika ditemukan, tempatkan sebagai halaman kedua.
- Jika tidak ditemukan, lanjutkan proses merger.
- Jangan menghentikan aplikasi hanya karena dokumen Surat Kontrol tidak tersedia.

### STEP 9 - Menentukan Halaman Ringkasan Rawat Jalan

Cari halaman yang mengandung kata kunci:

```text
RINGKASAN RAWAT JALAN
```

Halaman tersebut harus ditempatkan pada:

**HALAMAN 3**

Gunakan ekstraksi teks PDF dan OCR jika diperlukan.

### STEP 10 - Merger Seluruh Dokumen Penunjang

Ambil seluruh file PDF yang memiliki awalan:

```text
4.
```

Gabungkan seluruh dokumen tersebut ke dalam file PDF utama.

Ketentuan:
- Semua file dengan awalan `4.` harus diproses.
- Urutan penggabungan mengikuti urutan nama file secara konsisten.
- Setiap halaman dokumen penunjang harus dipertahankan.
- Jangan menghilangkan halaman dokumen penunjang.
- Dokumen penunjang ditempatkan setelah Ringkasan Rawat Jalan.

Contoh:

```text
4. kronologi.pdf
4. hasil_lab.pdf
4. radiologi.pdf
4. terapi.pdf
4. usg.pdf
```

Seluruh dokumen tersebut digabungkan ke dalam PDF utama.

### STEP 11 - Menentukan Halaman Billing Pasien

Cari halaman yang mengandung kata kunci:

```text
DETAIL TAGIHAN OUTPATIENT
```

Halaman tersebut menjadi penanda awal dokumen Billing Pasien.

Selanjutnya:
1. Temukan halaman pertama yang mengandung kata kunci tersebut.
2. Ambil halaman tersebut.
3. Ambil seluruh halaman setelahnya secara berurutan.
4. Berhenti setelah menemukan halaman yang mengandung kata kunci:

```text
Dicetak Oleh
```

5. Tempatkan seluruh halaman Billing tersebut di bagian paling akhir PDF hasil merger.

Ketentuan:
- Halaman `DETAIL TAGIHAN OUTPATIENT` harus ikut dimasukkan.
- Halaman `Dicetak Oleh` juga harus ikut dimasukkan.
- Jika `Dicetak Oleh` tidak ditemukan, jangan menghapus atau menghilangkan halaman billing yang sudah ditemukan.
- Jika billing tidak ditemukan, lanjutkan proses tanpa menghentikan aplikasi.

## 6. Hasil Akhir

Setelah seluruh proses selesai, salin hasil PDF ke root directory.

Contoh:

```text
SIMPEL_MERGER_RWJ/
│
├── venv/
├── simpel_merger_rwj.py
├── rwj-01-merged.md
│
├── 0174R0141126V000949/
│   ├── 1. SEP.pdf
│   ├── 2. Surat Kontrol.pdf
│   ├── 3. Ringkasan.pdf
│   ├── 4. kronologi.pdf
│   ├── 4. hasil_lab.pdf
│   └── billing.pdf
│
└── 0174R0141126V000949.pdf
```

Nama PDF hasil akhir harus sama dengan nama folder pasien.

## 7. Urutan Final Halaman PDF

Urutan dokumen hasil merger wajib mengikuti ketentuan berikut:

| Urutan | Dokumen | Keterangan |
|---|---|---|
| 1 | Surat Eligibilitas Peserta | Wajib menjadi halaman pertama |
| 2 | Surat Kontrol | Jika tersedia |
| 3 | Ringkasan Rawat Jalan | Setelah SEP dan Surat Kontrol |
| 4 | Penunjang | Seluruh dokumen berawalan `4.` |
| Terakhir | Billing Pasien | Mulai DETAIL TAGIHAN OUTPATIENT sampai Dicetak Oleh |

Jika Surat Kontrol tidak tersedia, dokumen berikutnya harus menyesuaikan posisi halaman tanpa menyisakan halaman kosong.

## 8. Ketentuan Teknis dan Keamanan

1. Gunakan Python sebagai bahasa pemrograman utama.
2. Gunakan virtual environment `venv`.
3. Gunakan library PDF yang sesuai untuk membaca, memproses, dan menggabungkan PDF.
4. Gunakan OCR sebagai fallback jika PDF tidak memiliki teks yang dapat diekstrak.
5. Jangan menghapus file asli JPG, JPEG, PNG, maupun PDF.
6. Jangan mengubah isi dokumen asli.
7. Hindari duplikasi halaman ketika menyusun dokumen.
8. Pastikan file hasil merger tidak rusak.
9. Gunakan penanganan error untuk setiap folder pasien agar kegagalan satu folder tidak menghentikan pemrosesan folder lainnya.
10. Jika hasil PDF sudah tersedia, gunakan mekanisme overwrite yang aman agar tidak terjadi penumpukan halaman akibat merger berulang.
11. Gunakan file sementara saat menyusun PDF dan lakukan penggantian file utama setelah proses berhasil.
12. Berikan informasi progres pemrosesan setiap folder dan status keberhasilan atau kegagalan.

## 9. Output Log

Aplikasi harus menampilkan informasi proses melalui terminal.

Contoh:

```text
========================================
       SIMPEL MERGER RWJ
========================================

[INFO] Membaca root directory...
[INFO] Ditemukan 3 folder pasien.

[1/3] Memproses: 0174R0141126V000949

[OK] Rename gambar selesai.
[OK] Convert JPG/PNG menjadi PDF.
[OK] Membuat file PDF utama.
[OK] SEP ditemukan.
[OK] Surat Kontrol ditemukan.
[OK] Ringkasan Rawat Jalan ditemukan.
[OK] Dokumen Penunjang berhasil digabungkan.
[OK] Billing berhasil ditemukan dan digabungkan.

[SUCCESS] 0174R0141126V000949.pdf

========================================
SELURUH PROSES SELESAI
========================================
```

## 10. Prinsip Pengembangan

- Buat kode yang modular dan mudah dikembangkan.
- Pisahkan fungsi pembacaan folder, rename gambar, konversi gambar, ekstraksi teks, OCR, pencarian halaman, dan merger PDF.
- Hindari penggunaan nama folder atau nama file yang hardcode.
- Pastikan aplikasi dapat menangani banyak folder pasien sekaligus.
- Prioritaskan keamanan dokumen pasien dan integritas file asli.
- Jangan menghapus file atau folder apa pun secara otomatis.

**Target akhir:** Satu folder pasien menghasilkan satu file PDF dengan urutan dokumen sesuai standar SIMPEL MERGER RWJ.