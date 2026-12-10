# SIMPEL MERGER
## Automated Medical PDF Merger

## 1. IDENTITAS APLIKASI

**Application Name:** SIMPEL MERGER

**Main Function:** Automated PDF Processing and Merging

**Tujuan:**

Membuat aplikasi Python untuk membaca seluruh folder pasien di dalam root directory, memproses dokumen setiap pasien, mengurutkan halaman PDF berdasarkan ketentuan yang telah ditentukan, dan menghasilkan satu PDF final untuk setiap pasien.

**PENTING:**

Nama folder pasien bersifat dinamis.

Contoh `0174R0141126V000949` hanyalah ilustrasi. Jangan pernah menggunakan nama tersebut sebagai nama folder atau nama file yang di-hardcode.

Nama PDF hasil merger harus selalu mengikuti nama folder pasien yang sedang diproses.

## 2. STRUKTUR DIREKTORI

Contoh struktur root directory:

```text
SIMPEL-MERGER/
├── main.py
├── 0174R0141126V000949/
│   ├── 345.pdf
│   ├── 2.pdf
│   ├── radiologi.jpg
│   └── laboratorium.png
├── 0174R0141126V000950/
│   ├── 345.pdf
│   ├── 2.pdf
│   └── ekg.pdf
├── 0174R0141126V000951/
│   ├── 345.pdf
│   ├── 2.pdf
│   └── radiologi.pdf
└── ...
```

Struktur tersebut hanya contoh. Sistem harus mampu membaca berapa pun jumlah folder pasien yang tersedia.

## 3. URUTAN DOKUMEN FINAL

Hasil PDF harus mengikuti urutan berikut:

1. Surat Eligibilitas Peserta (SEP).
2. Surat Permintaan Rawat Inap / ODC.
3. Triage.
4. Seluruh halaman dari file `2.pdf`, ditempatkan sebelum Ringkasan Pasien Pulang.
5. Ringkasan Pasien Pulang.
6. Semua Dokumen Penunjang:
   - Radiologi.
   - Laboratorium.
   - CTG.
   - EKG.
   - Laporan Hasil Operasi.
   - Laporan Kebidanan.
7. Billing Pasien.

Ketentuan:
- Seluruh halaman yang tidak dipindahkan harus tetap dipertahankan.
- Dokumen penunjang tidak boleh dihilangkan.
- Urutan halaman asli dalam setiap dokumen harus dipertahankan.
- Tidak boleh ada pencampuran dokumen antarfolder pasien.

## 4. ALUR EKSEKUSI SCRIPT

### STEP 1 — MEMBACA ROOT DIRECTORY

1. Tentukan root directory berdasarkan lokasi `main.py`.
2. Baca seluruh folder yang berada langsung di dalam root directory.
3. Jangan menggunakan nama folder tertentu secara manual.
4. Abaikan file yang berada langsung di root directory.
5. Abaikan folder output, folder temporary, dan folder sistem milik aplikasi.
6. Simpan seluruh nama folder pasien ke dalam array.

Contoh implementasi:

```python
import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

folders = [
    folder
    for folder in os.listdir(ROOT_DIR)
    if os.path.isdir(os.path.join(ROOT_DIR, folder))
]

folders.sort()

print(f"Total folder pasien: {len(folders)}")
print(f"Daftar folder: {folders}")
```

### STEP 2 — MEMPROSES ARRAY FOLDER

1. Lakukan iterasi terhadap array `folders`.
2. Ambil folder berdasarkan index.
3. Gunakan nama folder tersebut sebagai identitas pasien.
4. Buat path direktori pasien secara dinamis.

Contoh:

```python
for folder_name in folders:

    patient_dir = os.path.join(ROOT_DIR, folder_name)

    output_filename = f"{folder_name}.pdf"

    print(f"Memproses pasien: {folder_name}")
```

**DILARANG:**

```python
# SALAH: Jangan hardcode nama pasien
patient_name = "0174R0141126V000949"
```

### STEP 3 — MEMBACA SELURUH FILE DALAM FOLDER

1. Masuk ke folder pasien.
2. Baca seluruh file di dalamnya.
3. Identifikasi file berdasarkan ekstensi.
4. Identifikasi file `345.pdf`.
5. Identifikasi file `2.pdf`.
6. Catat seluruh file lainnya.

Contoh:

```python
files = os.listdir(patient_dir)

pdf_files = [
    file for file in files
    if file.lower().endswith(".pdf")
]

image_files = [
    file for file in files
    if file.lower().endswith((".jpg", ".jpeg", ".png"))
]
```

### STEP 4 — KONVERSI GAMBAR MENJADI PDF

Jika terdapat file JPG, JPEG, atau PNG:

1. Konversikan gambar menjadi PDF.
2. Pertahankan nama file asli.
3. Simpan PDF hasil konversi dalam folder pasien yang sama.
4. Jangan menghapus gambar asli.
5. Jangan menimpa PDF yang sudah ada.
6. Pastikan hasil konversi berhasil.

Contoh:

```text
radiologi.jpg       → radiologi.pdf
laboratorium.png    → laboratorium.pdf
ekg.jpeg            → ekg.pdf
```

### STEP 5 — MEMBUAT PDF KERJA

1. Cari file `345.pdf`.
2. Jika tidak ditemukan, catat error dan lanjutkan ke folder berikutnya.
3. Copy file `345.pdf`.
4. Berikan nama berdasarkan nama folder pasien.

Contoh dinamis:

```python
source_pdf = os.path.join(patient_dir, "345.pdf")

working_pdf = os.path.join(
    patient_dir,
    f"{folder_name}.pdf"
)
```

Jika folder bernama `0174R0141126V000949`, hasilnya:

`0174R0141126V000949.pdf`

Jika folder bernama `0174R0141126V000950`, hasilnya:

`0174R0141126V000950.pdf`

Tidak boleh ada nama pasien yang di-hardcode.

Jangan mengubah file sumber `345.pdf`.

### STEP 6 — MEMINDAHKAN HALAMAN SEP

Buka PDF kerja dan cari halaman yang mengandung kata kunci:

```text
SURAT ELEGIBILTAS PESERTA
```

Ketentuan:

1. Periksa seluruh halaman PDF.
2. Identifikasi halaman yang mengandung kata kunci.
3. Ambil halaman tersebut.
4. Pindahkan ke posisi halaman pertama.
5. Hapus posisi aslinya dari urutan halaman.
6. Jangan menggandakan halaman.

### STEP 7 — MEMINDAHKAN SURAT PERMINTAAN RAWAT INAP

Cari kata kunci:

```text
SURAT PERMINTAAN RAWAT INAP/ ODC
```

Ketentuan:

1. Identifikasi halaman yang mengandung kata kunci.
2. Ambil halaman tersebut.
3. Ambil satu halaman setelahnya.
4. Letakkan kedua halaman tersebut setelah SEP.
5. Pertahankan urutan keduanya.
6. Hapus posisi asli agar tidak terjadi duplikasi.

### STEP 8 — MEMASUKKAN FILE 2.PDF

1. Cari file `2.pdf` di dalam folder pasien.
2. Baca seluruh halaman.
3. Copy seluruh halaman ke PDF kerja.
4. Cari halaman yang mengandung kata kunci:

```text
RINGKASAN PASIEN PULANG
```

5. Sisipkan seluruh halaman `2.pdf` tepat sebelum halaman Ringkasan Pasien Pulang.
6. Pertahankan urutan asli halaman `2.pdf`.
7. Jangan mengubah file sumber `2.pdf`.

### STEP 9 — MEMINDAHKAN BILLING PASIEN

Cari kata kunci:

```text
DETAIL TAGIHAN INPATIENT
```

Ketentuan:

1. Identifikasi halaman yang mengandung kata kunci.
2. Ambil halaman tersebut.
3. Ambil seluruh halaman berikutnya secara berurutan.
4. Berhenti ketika menemukan halaman yang mengandung:

```text
Total Transaksi
```

5. Halaman Total Transaksi wajib ikut diambil.
6. Pindahkan seluruh halaman billing ke bagian paling akhir PDF.
7. Pertahankan urutan asli halaman billing.
8. Jangan menggandakan halaman.

### STEP 10 — MENYIMPAN PDF FINAL

Setelah seluruh proses berhasil:

1. Validasi susunan halaman.
2. Simpan PDF final di dalam folder pasien.
3. Gunakan nama dinamis berdasarkan nama folder pasien.
4. Copy PDF final ke root directory script.
5. Jangan menghapus file sumber maupun file hasil konversi.

Contoh:

```text
SIMPEL-MERGER/
├── main.py
├── 0174R0141126V000949/
│   ├── 345.pdf
│   ├── 2.pdf
│   ├── radiologi.jpg
│   ├── radiologi.pdf
│   └── 0174R0141126V000949.pdf
├── 0174R0141126V000950/
│   ├── 345.pdf
│   ├── 2.pdf
│   └── 0174R0141126V000950.pdf
├── 0174R0141126V000949.pdf
└── 0174R0141126V000950.pdf
```

### STEP 11 — LOOPING SELURUH FOLDER

Setelah satu folder selesai:

1. Kembali ke array `folders`.
2. Ambil index berikutnya.
3. Jalankan kembali STEP 3 sampai STEP 10.
4. Lakukan sampai seluruh folder selesai.
5. Jika terjadi error pada satu folder, catat error dan lanjutkan folder lainnya.

## 5. VALIDASI DAN PENANGANAN ERROR

| Kondisi | Tindakan |
|---|---|
| `345.pdf` tidak ditemukan | Skip folder dan catat error |
| `2.pdf` tidak ditemukan | Catat error, hasil tidak lengkap |
| SEP tidak ditemukan | Catat error |
| Surat Permintaan Rawat Inap tidak ditemukan | Catat error |
| Ringkasan Pasien Pulang tidak ditemukan | Catat error |
| Billing tidak ditemukan | Catat error |
| Total Transaksi tidak ditemukan | Catat error |
| PDF rusak | Catat error |
| Gambar gagal dikonversi | Catat error |
| OCR gagal | Catat error |
| Hasil merger sudah tersedia | Jangan menimpa tanpa validasi |

## 6. TEKNOLOGI

Gunakan Python dengan library:

- `pypdf`: manipulasi dan merger halaman PDF.
- `PyMuPDF`: ekstraksi teks PDF.
- `Pillow`: konversi gambar menjadi PDF.
- `pytesseract`: OCR dokumen hasil scan.
- `logging`: pencatatan proses.

## 7. LAPORAN PROSES

Setiap folder pasien harus memiliki laporan proses.

Contoh:

```text
========================================
SIMPEL MERGER
========================================

Patient Folder: 0174R0141126V000949

[OK] Folder detected
[OK] 345.pdf found
[OK] 2.pdf found
[OK] Image conversion completed
[OK] SEP identified
[OK] Inpatient request identified
[OK] Additional pages extracted
[OK] 2.pdf inserted
[OK] Billing identified
[OK] Total Transaksi identified
[OK] PDF merged successfully
[OK] Final PDF copied to root

STATUS: SUCCESS
========================================
```

## 8. ATURAN WAJIB UNTUK CODEX

1. Jangan hardcode nama folder pasien.
2. Jangan hardcode nama PDF hasil merger.
3. Selalu gunakan `folder_name` dari hasil pembacaan root directory.
4. Jangan menghapus file apa pun.
5. Jangan mengubah file sumber `345.pdf` dan `2.pdf`.
6. Jangan menggabungkan dokumen dari folder berbeda.
7. Jangan menghilangkan halaman yang tidak dikenali.
8. Gunakan OCR apabila PDF tidak memiliki teks digital.
9. Gunakan temporary file untuk mencegah kerusakan PDF.
10. Proses setiap folder secara independen.
11. Lanjutkan ke folder berikutnya jika satu folder gagal.
12. Pastikan file final hanya dipublikasikan setelah validasi berhasil.

## 9. TARGET AKHIR

Aplikasi harus dapat membaca seluruh folder pasien secara otomatis tanpa mengetahui nama folder sebelumnya.

Untuk setiap folder pasien:

- Menghasilkan satu PDF final.
- Nama PDF mengikuti nama folder pasien.
- Urutan dokumen mengikuti ketentuan.
- File final tersimpan di dalam folder pasien dan root directory.
- File sumber tetap aman dan tidak berubah.

**PRINSIP UTAMA:**

`FOLDER NAME = PATIENT IDENTITY = FINAL PDF NAME`

Nama folder adalah sumber identitas dinamis untuk seluruh proses merger.