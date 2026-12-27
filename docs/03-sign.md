# 03-sign --- Penyempurnaan Deteksi Nama Dokter dan Koordinat Tanda Tangan

Dokumen ini melanjutkan `02-sign.md` untuk aplikasi **SIMPEL MERGER
SIGN**. Baca `01-sign.md`, `02-sign.md`, dan dokumen ini sebelum
mengubah kode. Pertahankan seluruh aturan sebelumnya yang tidak
bertentangan. Instruksi terbaru ini berfokus pada peningkatan deteksi
nama dokter di sekitar penanda tanda tangan.

## 1. File yang menjadi fokus

-   Perbarui `simpel_merger_sign.py`.
-   Periksa fungsi pencarian penanda, ekstraksi teks, identifikasi nama
    dokter, dan penyimpanan koordinat sebelum mengubah kode.
-   Utamakan memperbaiki fungsi yang ada; jangan membuat ulang program
    tanpa alasan.
-   Jangan menghapus file atau folder apa pun.

## 2. Temukan koordinat penanda

Pada setiap halaman PDF target:

1.  Cari penanda `Tanda Tangan & Nama Jelas Dokter`.
2.  Temukan dan simpan koordinat aktual penanda pada halaman tersebut.
3.  Normalisasi variasi spasi, line break, dan kapitalisasi untuk
    pencarian penanda.
4.  Simpan nomor halaman, teks penanda, dan bounding box-nya.
5.  Jika penanda muncul beberapa kali, proses setiap kemunculan secara
    terpisah. Jangan mencampur area tanda tangan yang berbeda.

## 3. Ambil blok teks di atas penanda

1.  Setelah koordinat penanda ditemukan, ambil seluruh blok teks yang
    berada di atas penanda pada halaman yang sama.
2.  Batasi pencarian pada area vertikal yang wajar dan terukur
    berdasarkan ukuran halaman serta posisi penanda. Jangan mengambil
    seluruh halaman tanpa batas.
3.  Gunakan koordinat blok teks, bukan hanya urutan string hasil
    ekstraksi.
4.  Periksa beberapa blok yang berdekatan karena nama dokter mungkin
    terpecah menjadi beberapa baris atau blok.
5.  Jangan mengambil teks di bawah penanda atau teks jauh dari area
    tanda tangan.
6.  Jika belum ditemukan kandidat, perluas area secara terbatas dan
    terkontrol sebelum menyatakan nama tidak ditemukan.
7.  Catat batas area pencarian dan teks yang ditemukan untuk keperluan
    diagnosis.

## 4. Identifikasi nama dokter

1.  Cari pola nama yang diawali `dr` atau `dr.` pada blok teks hasil
    pencarian.
2.  Pencarian case-insensitive dan toleran terhadap spasi serta line
    break.
3.  Nama dapat disertai gelar, singkatan, tanda baca, atau keterangan
    spesialis.
4.  Jangan menganggap nama selalu berada dalam satu baris.
5.  Jangan menggunakan daftar nama dokter atau gelar yang di-hardcode.
6.  Pastikan kandidat berada di area relevan di atas penanda dan secara
    posisi berkaitan dengan penanda tersebut.
7.  Jangan memilih teks lain yang kebetulan diawali `dr` jika lokasinya
    tidak sesuai dengan area tanda tangan.

## 5. Gabungkan baris nama yang terpisah

Jika nama dokter terpecah menjadi beberapa baris atau blok:

1.  Identifikasi baris pertama yang diawali `dr` atau `dr.`.
2.  Periksa baris/blok berikutnya yang berdekatan secara vertikal dan
    horizontal.
3.  Gabungkan teks yang merupakan kelanjutan nama atau gelar dokter
    dengan urutan baca yang benar.
4.  Normalisasi spasi hasil penggabungan tanpa menghilangkan bagian nama
    atau gelar.
5.  Hentikan penggabungan ketika ditemukan teks yang jelas bukan bagian
    nama atau batas area pencarian terlampaui.
6.  Jangan menggabungkan teks dari kolom atau bagian dokumen berbeda
    hanya karena posisinya berdekatan.
7.  Simpan teks asli dan teks hasil normalisasi untuk proses pencocokan
    PNG.

## 6. Prioritaskan kandidat terdekat dengan penanda

Jika terdapat lebih dari satu kandidat:

1.  Hitung jarak vertikal antara batas bawah bounding box nama dan batas
    atas penanda.
2.  Prioritaskan kandidat yang paling dekat secara vertikal.
3.  Gunakan keselarasan horizontal dan kedekatan dalam blok teks sebagai
    faktor pendukung.
4.  Kandidat tetap harus memenuhi pola nama `dr` atau `dr.`.
5.  Jangan memilih berdasarkan jarak saja jika koordinat horizontal
    menunjukkan kandidat berasal dari kolom/area tanda tangan lain.
6.  Jika dua kandidat tetap sama kuat atau hubungannya dengan penanda
    tidak jelas, tandai ambigu. Jangan menebak.

## 7. Simpan koordinat untuk proses penyisipan

Untuk setiap dokter yang berhasil diidentifikasi, simpan
sekurang-kurangnya:

-   path PDF sumber;
-   nomor halaman;
-   nama dokter hasil ekstraksi;
-   nama dokter setelah normalisasi;
-   bounding box nama dokter;
-   bounding box penanda `Tanda Tangan & Nama Jelas Dokter`;
-   batas area pencarian;
-   informasi baris/blok yang digabungkan jika ada.

Gunakan struktur data yang jelas, misalnya dictionary/object di dalam
array/list `detected_doctors`. Pastikan sistem koordinat konsisten
dengan library PDF yang digunakan. Teruskan koordinat tersebut ke proses
pencocokan PNG dan penentuan lokasi penyisipan; jangan menggantinya
dengan perkiraan koordinat tetap.

## 8. Logging diagnosis

Catat:

-   halaman dan koordinat penanda;
-   batas area pencarian;
-   teks/blok yang dikumpulkan;
-   kandidat nama dokter;
-   baris yang digabungkan;
-   jarak vertikal dan keselarasan horizontal kandidat;
-   kandidat yang dipilih beserta alasannya;
-   kandidat ambigu atau nama yang gagal diidentifikasi;
-   koordinat nama dan penanda yang disimpan.

Hindari log umum seperti `tidak ada nama dokter` tanpa informasi area
dan teks yang telah diperiksa.

## 9. Kriteria penerimaan

Implementasi harus memastikan:

1.  Koordinat penanda ditemukan secara aktual.
2.  Ekstraksi dibatasi pada area di atas penanda.
3.  Pola `dr` dan `dr.` dikenali tanpa membedakan kapitalisasi.
4.  Nama multi-baris digabungkan dengan urutan benar.
5.  Kandidat terdekat diprioritaskan dengan mempertimbangkan posisi
    horizontal.
6.  Teks dari kolom/blok berbeda tidak tercampur.
7.  Koordinat nama dan penanda tersimpan dan dapat digunakan saat
    penyisipan.
8.  Kandidat ambigu tidak dipilih secara spekulatif.
9.  Tidak ada nama dokter, gelar, nomor halaman, atau koordinat contoh
    yang di-hardcode.
10. Seluruh aturan keamanan dan output dari `01-sign.md` serta
    `02-sign.md` tetap dipertahankan.

Lakukan pengujian menggunakan dokumen uji atau salinan PDF. Jangan
mengubah atau menghapus dokumen sumber.

## 10. Contoh nama hanya ilustrasi

`dr. Ragil Adi Sampurna, Sp. N` hanya contoh pola nama dan gelar. Nama
dokter sebenarnya harus selalu diperoleh dari PDF yang sedang diproses.
Jangan hardcode contoh tersebut atau nama dokter lainnya.

## 11. Batasan perubahan dan laporan

-   Pertahankan pemindaian PDF, pengurutan array target, pencocokan PNG,
    dan keamanan output dari dokumen sebelumnya.
-   Fokus pada deteksi penanda, pengambilan blok teks, penggabungan
    baris, pemilihan kandidat, dan penyimpanan koordinat.
-   Jangan menghapus file atau folder apa pun.
-   Setelah implementasi, laporkan fungsi yang diperbarui, metode
    penentuan area pencarian, cara penggabungan baris, aturan pemilihan
    kandidat, struktur koordinat, serta hasil pengujian yang benar-benar
    dijalankan.
