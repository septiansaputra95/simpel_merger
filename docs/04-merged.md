# SIMPEL MERGER --- UPDATE 04

## Aplikasi

**SIMPEL MERGER**

## Tujuan

Melanjutkan aturan pada `03-merged.md` dan memperbarui implementasi di
`simpel_merger.py`.

Dokumen ini adalah instruksi terbaru. Jika ada aturan di `03-merged.md`
yang bertentangan, ikuti dokumen ini.

**PENTING** - Jangan menulis ulang seluruh aplikasi jika tidak
diperlukan. - Baca kode yang sudah ada sebelum mengubahnya. -
Pertahankan aturan lama yang tidak bertentangan. - Jangan menghapus file
atau folder apa pun. - Jangan menghapus atau menimpa file sumber PDF
maupun gambar. - Nama folder pasien dan nama file output harus dinamis.
Jangan hardcode nama contoh.

------------------------------------------------------------------------

## 1. Format akhir dokumen

Urutan dokumen akhir:

1.  Surat Eligibilitas Peserta (SEP)
2.  Surat Permintaan Rawat Inap
3.  Triage
4.  Ringkasan Pasien Pulang
5.  Semua dokumen penunjang: Radiologi, Laboratorium, CTG, EKG, laporan
    hasil operasi, laporan kebidanan, dan dokumen gambar/foto relevan
    lainnya
6.  Billing pasien

Pertahankan mekanisme penyusunan dokumen sebelumnya, kecuali yang secara
khusus diperbarui di dokumen ini.

## 2. Penanganan file bernama dasar `2`

Aturan terbaru menggantikan instruksi sebelumnya yang mewajibkan folder
dilewati jika `2.pdf` tidak ditemukan.

1.  Periksa apakah di folder pasien terdapat file PDF dengan nama dasar
    (stem) tepat `2`, misalnya `2.pdf`. Pengecekan ekstensi tidak
    membedakan huruf besar/kecil.
2.  Tidak perlu memeriksa isi file untuk memastikan keberadaannya.
3.  Jika ditemukan, gabungkan seluruh halaman PDF tersebut ke PDF utama
    pasien.
4.  Letakkan seluruh halaman file tersebut tepat sebelum halaman yang
    mengandung teks `RINGKASAN PASIEN PULANG`.
5.  Pertahankan urutan halaman asli dari file tersebut.
6.  Jika tidak ditemukan, **JANGAN skip folder pasien**. Catat di log
    bahwa file bernama dasar `2` tidak ditemukan, lalu lanjutkan seluruh
    proses merger lainnya.
7.  Jika file `2` tidak tersedia, jangan memaksakan pencarian atau
    deteksi Triage dari file tersebut.
8.  Jika teks `RINGKASAN PASIEN PULANG` tidak ditemukan saat file `2`
    tersedia, jangan menebak posisi penyisipan. Catat error dan jangan
    menghasilkan output yang diam-diam salah urutan.
9.  Jangan memasukkan output utama dari proses sebelumnya sebagai input.
    Hindari duplikasi halaman saat aplikasi dijalankan ulang.

## 3. Rename semua file gambar

Sebelum konversi, periksa semua file gambar dalam folder pasien dengan
ekstensi: - `.jpg` - `.jpeg` - `.png`

Aturan: 1. Jika nama file belum diawali prefix `4.`, tambahkan prefix
tersebut. 2. Jika sudah diawali `4.`, jangan rename lagi. 3. Terapkan
secara dinamis pada semua gambar; jangan hardcode nama file tertentu. 4.
Jangan mengubah nama file selain gambar. 5. Periksa apakah nama tujuan
sudah digunakan. Jangan menimpa file yang sudah ada. Jika konflik, catat
error dan lanjutkan dengan aman. 6. Pastikan proses idempotent: tidak
boleh menghasilkan nama seperti `4. 4. kronologi.jpg` ketika aplikasi
dijalankan berulang kali.

Contoh: \| Nama awal \| Nama setelah rename \| \|---\|---\| \|
`kronologi.jpg` \| `4. kronologi.jpg` \| \| `radiologi.png` \|
`4. radiologi.png` \| \| `hasil-lab.jpeg` \| `4. hasil-lab.jpeg` \| \|
`4. CTG.png` \| Tetap `4. CTG.png` \|

**INGAT:** `kronologi.jpg` hanya contoh, bukan nama file tetap.

## 4. Konversi gambar menjadi PDF

Setelah pemeriksaan dan rename selesai: 1. Konversi seluruh JPG/JPEG/PNG
menjadi PDF. 2. Simpan PDF di folder pasien yang sama. 3. Pertahankan
nama dasarnya: `4. kronologi.jpg` menjadi `4. kronologi.pdf`. 4. Jangan
menghapus atau mengubah file gambar asli. 5. Pertahankan orientasi dan
proporsi gambar. 6. Jika PDF tujuan sudah ada, jangan overwrite
sembarangan. Validasi apakah hasil konversi sudah sesuai; jika tidak
dapat dipastikan, catat konflik dan jangan menimpa. 7. Kegagalan
konversi satu gambar tidak boleh menghentikan pemrosesan folder pasien
lain.

## 5. Merge PDF penunjang berawalan `4`

1.  Setelah konversi selesai, cari semua PDF dalam folder pasien yang
    nama filenya diawali karakter `4`.
2.  Gabungkan seluruh halaman dari PDF tersebut ke PDF utama.
3.  Urutkan nama file secara ascending/alphabetical agar hasil
    konsisten.
4.  Pertahankan urutan halaman di dalam setiap PDF.
5.  Sisipkan seluruh halaman penunjang tepat sebelum halaman yang
    mengandung teks `DETAIL TAGIHAN INPATIENT`.
6.  Jangan memasukkan PDF utama hasil proses sebelumnya sebagai sumber
    penunjang.
7.  Jangan memasukkan `345.pdf`, file bernama dasar `2`, atau PDF lain
    yang tidak berawalan `4` ke kelompok penunjang.
8.  Pastikan setiap PDF penunjang hanya masuk satu kali saat aplikasi
    dijalankan ulang.
9.  Jika `DETAIL TAGIHAN INPATIENT` tidak ditemukan, jangan menebak
    posisi. Catat error dan pertahankan output sebelumnya bila validasi
    gagal.

## 6. Nama PDF utama dinamis

Nama PDF utama mengikuti nama folder pasien.

Contoh: - Folder: `0174R0141126V000949` - PDF utama:
`0174R0141126V000949.pdf`

Nama tersebut hanya contoh. Ambil nama folder pasien yang sedang
diproses, jangan hardcode. Pertahankan lokasi penyimpanan output yang
sudah ditetapkan aplikasi.

## 7. Urutan proses yang diharapkan

Untuk setiap folder pasien: 1. Terapkan pengecualian folder sesuai
aturan sebelumnya. 2. Temukan sumber PDF dan susun dokumen utama sesuai
aturan lama. 3. Periksa file PDF bernama dasar `2`. 4. Jika file `2`
ada, sisipkan seluruh halamannya sebelum `RINGKASAN PASIEN PULANG`. Jika
tidak ada, catat dan lanjutkan tanpa skip folder. 5. Rename seluruh
JPG/JPEG/PNG yang belum diawali `4.`. 6. Konversi gambar menjadi PDF
dengan nama dasar yang sama. 7. Temukan seluruh PDF berawalan `4`,
urutkan secara ascending, lalu sisipkan sebelum
`DETAIL TAGIHAN INPATIENT`. 8. Susun Billing sesuai aturan sebelumnya.
9. Validasi urutan dan jumlah halaman. 10. Simpan output menggunakan
nama dinamis berdasarkan nama folder pasien. 11. Lanjutkan ke folder
berikutnya jika satu folder mengalami error.

## 8. Keamanan file dan proses berulang

-   Jangan menghapus file atau folder apa pun.
-   Jangan menghapus `345.pdf`, file bernama dasar `2`, JPG, JPEG, atau
    PNG.
-   Jangan menimpa file sumber.
-   Jangan membaca PDF output lama sebagai input baru.
-   Hindari duplikasi halaman pada proses berulang.
-   Gunakan file sementara untuk menyusun hasil.
-   Validasi file sementara sebelum mengganti atau menyalin output
    final.
-   Jika proses gagal atau validasi tidak lolos, pertahankan output
    sebelumnya.
-   Proses setiap folder pasien secara independen.

## 9. Logging

Catat: - Folder pasien yang sedang diproses. - File bernama dasar `2`
ditemukan atau tidak. - Jumlah halaman file `2` yang disisipkan. -
Halaman tempat `RINGKASAN PASIEN PULANG` ditemukan. - Nama gambar
sebelum dan sesudah rename. - Status konversi setiap gambar. - Daftar
PDF berawalan `4` yang ditemukan. - Halaman tempat
`DETAIL TAGIHAN INPATIENT` ditemukan. - Jumlah halaman penunjang yang
disisipkan. - Status validasi dan penyimpanan output. - Error setiap
folder.

## 10. Instruksi implementasi untuk Codex

Lakukan perubahan pada `simpel_merger.py`.

Sebelum mengubah kode: 1. Baca `01-merged.md`, `02-merged.md`,
`03-merged.md`, dan dokumen ini jika tersedia. 2. Baca seluruh isi
`simpel_merger.py`. 3. Petakan fungsi dan alur aplikasi. 4. Identifikasi
aturan lama yang bertentangan. 5. Perbarui fungsi yang ada; jangan
membuat fungsi duplikat tanpa alasan.

Setelah perubahan: 1. Tampilkan ringkasan perubahan dan fungsi yang
diubah/ditambahkan. 2. Jelaskan bahwa folder tanpa file bernama dasar
`2` tetap diproses. 3. Jelaskan penyisipan file `2` sebelum
`RINGKASAN PASIEN PULANG`. 4. Jelaskan penerapan prefix `4.` tanpa
rename berulang. 5. Jelaskan penyisipan PDF berawalan `4` sebelum
`DETAIL TAGIHAN INPATIENT`. 6. Jalankan pemeriksaan sintaks dan
pengujian yang memungkinkan. 7. Jangan menghapus file apa pun. 8. Jangan
hardcode nama file contoh.

**Prioritas:** Dokumen ini menggantikan aturan `03-merged.md` yang
menyatakan folder pasien harus dilewati jika `2.pdf` tidak ditemukan.
Aturan terbaru: folder tetap diproses; penyisipan file `2` hanya
dilakukan jika file tersedia.
