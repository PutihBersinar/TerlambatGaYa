---
version: 1
slug: "app-py"
primary_target: "app.py"
related_targets: []
---

# Surface brief: app.py (halaman prediksi)

- Scope: satu halaman Streamlit, form input 6 data pembelian (harga Rp, berat kg) + hasil prediksi.
- Mode: Operate.
- Audiens: juri/pengunjung exhibition di laptop meja stan; dosen/mentor penilai.
- Job: isi atau pilih contoh skenario, tekan prediksi, pahami label, peluang, alasan, dan batas model.
- Proof: metrik uji dari t3_metadata.json saja.
- Constraints: komponen Streamlit standar; Bahasa Indonesia + istilah teknis Inggris; tanpa klaim di luar notebook; hindari kesan template Streamlit mentah, terlalu teknis, melebih-lebihkan model, dan terlalu ramai.
- Open decisions: prediksi massal (CSV) di luar scope.

## Direction contract

THESIS: Aplikasi Streamlit standar yang dikerjakan rapi; idenya: setiap prediksi tampil bersama peluang terhadap threshold, alasan dari model, dan batas model. Menolak hasil berupa label saja dan nada yang melebih-lebihkan.

OWN-WORLD: Kanon Streamlit setara galeri resmi: latar putih, panel sekunder abu kebiruan, satu aksen biru tua untuk aksi utama, tipografi bawaan Streamlit, satu kolom baca. Status Terlambat/Tepat waktu selalu teks + ikon + warna.

STORY: Pengunjung memilih satu contoh skenario atau mengubah form, menekan "Prediksi keterlambatan", membaca label dan peluang, melihat faktor yang paling menggeser peluang, lalu tahu seberapa jauh tebakan bisa dipercaya.

FIRST VIEWPORT: Sidebar berisi tombol contoh skenario di atas form input dan tombol Prediksi. Area utama: judul, satu kalimat penjelasan, lalu panel hasil (atau empty state yang mengajarkan langkahnya) dengan label besar dan peluang di samping threshold.

FORM: canon (standing exit dipilih pengguna; patokan: galeri resmi Streamlit); seed:e4134d76ee342ec2.

FINISH: "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
