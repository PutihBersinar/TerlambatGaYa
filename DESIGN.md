# Design

Sistem visual TerlambatGaYa: kanon Streamlit yang dikerjakan rapi, dengan patokan kualitas galeri resmi Streamlit. Dipilih pengguna sebagai "tampilan standar" pada sesi Impeccable (mode Operate, roll terbatas tanpa katalog).

## Prinsip

- Komponen Streamlit standar; identitas datang dari kejelasan hasil, bukan dekorasi.
- Satu kolom baca di area utama; form dan contoh skenario di panel samping.
- Setiap status (Terlambat / Tepat waktu) tampil sebagai teks + ikon + warna, tidak pernah warna saja.
- Angka di layar dibaca dari `t3_metadata.json` atau dihitung dari model.

## Warna (`.streamlit/config.toml`)

| Token | Nilai | Pemakaian | Kontras |
|---|---|---|---|
| primaryColor | `#1b64be` | tombol utama, progress bar, link | putih di atasnya 5,81:1 |
| backgroundColor | `#ffffff` | latar area utama | |
| secondaryBackgroundColor | `#f3f5f8` | panel samping | teks 14,46:1 |
| textColor | `#1f2328` | teks utama | 15,80:1 di latar |
| caption (CSS) | `#57606a`, opacity 1 | keterangan kecil | menggantikan caption bawaan Streamlit yang hanya 4,1:1 |
| Status Terlambat | `st.error` bawaan | kotak hasil, ikon `schedule` | |
| Status Tepat waktu | `st.success` bawaan | kotak hasil, ikon `check_circle` | |

## Tipografi

- Font bawaan Streamlit (Source Sans), tanpa font tambahan.
- Hierarki: h1 judul aplikasi; h2 untuk setiap bagian (ukuran dikecilkan ke 1.5rem lewat CSS); label hasil memakai h3 di dalam kotak status.
- Lebar baca: paragraf, poin, dan caption dibatasi 72ch dengan `text-wrap: pretty`.

## Komponen

- **Contoh skenario:** tiga `st.button` selebar panel, di atas form.
- **Form:** `st.form` tanpa border, 6 isian dikelompokkan Pengiriman (moda, berat kg, kepentingan), Produk (harga Rp, diskon %), Pembeli (pembelian sebelumnya). Kategorikal memakai `selectbox` dengan label Indonesia + istilah asli; berat dan angka lain memakai `number_input` dengan batas dari data latih; harga memakai `select_slider` kelipatan Rp50.000 karena `number_input` tidak bisa menampilkan pemisah ribuan.
- **Panel hasil:** `st.container(border=True)` berisi sumber input, kotak status, `st.metric` peluang, `st.progress`, dan keterangan threshold.
- **Faktor penentu:** maksimal tiga baris dengan ikon panah naik/turun, hanya perubahan minimal 2 poin.
- **Batas model:** selalu tampil, tiga poin kalimat biasa + caption metrik teknis.

## State

- Kosong: `st.info` yang menjelaskan langkah, termasuk cara membuka panel di HP.
- Error: `st.error` saat model gagal dimuat, dengan langkah perbaikan, lalu `st.stop()`.
- Loading: tidak diperlukan; prediksi selesai seketika.

## Batasan yang diketahui

- Link "Skip to main content" bawaan Streamlit bergeser saat difokus (temuan detector Impeccable); tidak bisa diubah dari `app.py`.
- Progress bar tidak menandai posisi threshold; threshold ditulis di keterangan di bawahnya.
- Label nilai slider harga dipaksa satu baris lewat CSS (bawaan Streamlit memecahnya per huruf di panel sempit). Detector Impeccable menandainya kontras 1,0:1 karena mengira latarnya lingkaran slider; di layar label berada di atas panel abu-abu (sekitar 5,3:1).
