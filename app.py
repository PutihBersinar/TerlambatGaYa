"""TerlambatGaYa: menebak apakah paket e-commerce akan sampai terlambat, dari data saat pembelian."""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

MODEL_DIR = Path(__file__).parent / 'model'
sys.path.insert(0, str(MODEL_DIR))  # model.joblib memanggil t3_fitur.py saat dimuat

# Pilihan harga di form (Rp). Model hanya memakai kategorinya (murah/sedang/mahal), lihat metadata.
PILIHAN_HARGA = [5_000, 10_000, 15_000, 20_000, 25_000, 30_000, 40_000, 50_000, 75_000, 100_000, 150_000,
                 200_000, 250_000, 300_000, 400_000, 500_000, 750_000, 1_000_000, 1_500_000, 2_000_000,
                 3_000_000, 5_000_000, 10_000_000]

# Kunci form (satuan yang dilihat pengguna) -> kolom model (satuan dataset)
LABEL = {
    'Mode_of_Shipment': 'Moda pengiriman',
    'berat_kg': 'Berat barang (kg)',
    'Product_importance': 'Kepentingan produk',
    'harga_rp': 'Harga produk (Rp)',
    'Discount_offered': 'Diskon (%)',
    'Prior_purchases': 'Pembelian sebelumnya',
}
LABEL_PILIHAN = {
    'Mode_of_Shipment': {'Flight': 'Pesawat (Flight)', 'Road': 'Darat (Road)', 'Ship': 'Kapal (Ship)'},
    'Product_importance': {'low': 'Rendah (low)', 'medium': 'Sedang (medium)', 'high': 'Tinggi (high)'},
}
GRUP = {
    'Pengiriman': ['Mode_of_Shipment', 'berat_kg', 'Product_importance'],
    'Produk': ['harga_rp', 'Discount_offered'],
    'Pembeli': ['Prior_purchases'],
}
SKENARIO = {
    'Paket kecil Rp25.000, 0,5 kg': {'harga_rp': 25_000, 'berat_kg': 0.5},
    'Diskon besar': {'Discount_offered': 40},
    'Barang 3 kg': {'berat_kg': 3.0},
    'Barang 5 kg, diskon kecil': {'berat_kg': 5.0, 'Discount_offered': 3},
}

st.set_page_config(page_title='TerlambatGaYa', page_icon=':material/local_shipping:', layout='wide')

# Caption bawaan Streamlit memakai opacity 0.6 (kontras 4,1:1); dibuat solid agar lolos WCAG AA
st.markdown(
    """<style>
    [data-testid="stCaptionContainer"] { opacity: 1; }
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: #57606a; }
    [data-testid="stCaptionContainer"] a { color: #1b64be; }
    h2 { font-size: 1.5rem !important; }
    [data-testid="stSliderThumbValue"], [data-testid="stSliderThumbValue"] * {
        white-space: nowrap; word-break: normal; overflow-wrap: normal; width: max-content; }
    [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
    [data-testid="stCaptionContainer"] p { max-width: 72ch; text-wrap: pretty; }
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_resource
def muat_model():
    model = joblib.load(MODEL_DIR / 't3_model.joblib')
    with open(MODEL_DIR / 't3_metadata.json') as fh:
        return model, json.load(fh)


try:
    model, meta = muat_model()
except Exception as err:  # file hilang atau versi scikit-learn tidak cocok
    st.error(
        'Model gagal dimuat. Pastikan `t3_model.joblib`, `t3_fitur.py`, dan `t3_metadata.json` '
        'ada di folder `model/`, dan versi scikit-learn sama dengan yang tertulis '
        f'di `t3_metadata.json`.\n\nDetail: `{err}`',
        icon=':material/error:',
    )
    st.stop()

THRESHOLD = meta['threshold']
RENTANG = meta['rentang_numerik']
UMUM_MODEL = meta['nilai_umum']

# Batas dan nilai umum dalam satuan form
BATAS_RP = meta['kategori_harga']['batas_rupiah']
BERAT_DATA_MIN, BERAT_MAX = (round(v / 1000, 1) for v in RENTANG['Weight_in_gms'])
BERAT_MIN = 0.1  # paket < 1 kg umum di Indonesia, tapi tidak ada di data: dihitung sebagai BERAT_DATA_MIN
UMUM = {
    'Mode_of_Shipment': UMUM_MODEL['Mode_of_Shipment'],
    'berat_kg': round(UMUM_MODEL['Weight_in_gms'] / 1000, 1),
    'Product_importance': UMUM_MODEL['Product_importance'],
    'harga_rp': 50_000,  # contoh harga di kategori paling umum (murah); model hanya membaca kategorinya
    'Discount_offered': UMUM_MODEL['Discount_offered'],
    'Prior_purchases': UMUM_MODEL['Prior_purchases'],
}


def kategori_harga(rp):
    return next(k for k, (bawah, atas) in BATAS_RP.items() if rp >= bawah and (atas is None or rp < atas))


assert UMUM_MODEL['Kategori_Harga'] == kategori_harga(UMUM['harga_rp'])


def ke_model(isian):
    """Ubah isian form (Rp, kg) ke kolom model (kategori harga, gram)."""
    return {
        'Mode_of_Shipment': isian['Mode_of_Shipment'],
        'Kategori_Harga': kategori_harga(isian['harga_rp']),
        'Prior_purchases': isian['Prior_purchases'],
        'Product_importance': isian['Product_importance'],
        'Discount_offered': isian['Discount_offered'],
        'Weight_in_gms': max(isian['berat_kg'], BERAT_DATA_MIN) * 1000,
    }


def teks_nilai(kunci, nilai):
    if kunci == 'harga_rp':
        return 'Rp' + f'{nilai:,.0f}'.replace(',', '.') + f', {kategori_harga(nilai)}'
    if kunci == 'berat_kg':
        return f'{nilai:.1f}'.replace('.', ',') + ' kg'
    if kunci == 'Discount_offered':
        return f'{nilai}%'
    return LABEL_PILIHAN.get(kunci, {}).get(nilai, str(nilai))


for kunci, nilai in UMUM.items():
    st.session_state.setdefault(kunci, nilai)


def pakai_skenario(nama):
    isian = {**UMUM, **SKENARIO[nama]}
    st.session_state.update(isian)
    st.session_state['input_terakhir'] = isian
    st.session_state['sumber'] = f'Contoh: {nama}'


# Panel samping: contoh skenario + form
with st.sidebar:
    st.header('Coba contoh')
    st.caption('Mengisi form dengan nilai umum, lalu mengubah satu atau dua data.')
    for nama in SKENARIO:
        st.button(nama, on_click=pakai_skenario, args=(nama,), width='stretch')

    st.header('Atau isi sendiri')
    with st.form('form_input', border=False):
        for judul, daftar in GRUP.items():
            st.markdown(f'**{judul}**')
            for kunci in daftar:
                label = LABEL[kunci]
                if kunci in LABEL_PILIHAN:
                    st.selectbox(label, meta['pilihan_kategori'][kunci], key=kunci,
                                 format_func=lambda v, k=kunci: LABEL_PILIHAN[k][v])
                elif kunci == 'harga_rp':
                    st.select_slider(label, PILIHAN_HARGA, key=kunci,
                                     format_func=lambda v: teks_nilai('harga_rp', v),
                                     help='Model hanya membaca kategorinya: murah (di bawah Rp100.000), '
                                          'sedang (Rp100.000 sampai Rp500.000), mahal (di atas Rp500.000).')
                elif kunci == 'berat_kg':
                    st.number_input(label, min_value=BERAT_MIN, max_value=BERAT_MAX, step=0.1, format='%.1f',
                                    key=kunci, help=f'Data latih hanya berisi paket {teks_nilai(kunci, BERAT_DATA_MIN)} '
                                                    f'sampai {teks_nilai(kunci, BERAT_MAX)}. Paket yang lebih ringan '
                                                    f'dihitung sebagai {teks_nilai(kunci, BERAT_DATA_MIN)}.')
                else:
                    bawah, atas = RENTANG[kunci]
                    bantuan = ('Diskon dianggap dalam persen. ' if kunci == 'Discount_offered' else
                               'Berapa kali pembeli pernah belanja sebelumnya. ')
                    st.number_input(label, min_value=bawah, max_value=atas, step=1, key=kunci,
                                    help=bantuan + f'Rentang di data latih: {bawah} sampai {atas}')
        if st.form_submit_button('Prediksi keterlambatan', type='primary', width='stretch'):
            st.session_state['input_terakhir'] = {k: st.session_state[k] for k in UMUM}
            st.session_state['sumber'] = 'Data yang kamu isi'

# Area utama
st.title('TerlambatGaYa')
st.write('Menebak apakah paket e-commerce akan sampai terlambat dari 6 data yang sudah diketahui saat pembelian, '
         'lengkap dengan peluang, alasan, dan batas kemampuan modelnya.')

isian = st.session_state.get('input_terakhir')

if isian is None:
    st.info(
        '**Belum ada prediksi.** Pilih salah satu contoh di panel samping, atau isi form lalu tekan '
        '**Prediksi keterlambatan**. Di HP, buka panel lewat ikon **»** di kiri atas.',
        icon=':material/arrow_back:',
    )
else:
    # Baris 0 = isian asli; baris berikutnya = isian dengan satu data diganti ke nilai umumnya
    pembanding = [k for k in UMUM if isian[k] != UMUM[k]]
    baris = [ke_model(isian)] + [ke_model({**isian, k: UMUM[k]}) for k in pembanding]
    peluang_semua = model.predict_proba(pd.DataFrame(baris, columns=meta['kolom_input']))[:, 1]
    peluang = float(peluang_semua[0])
    terlambat = peluang >= THRESHOLD
    label = meta['label']['1' if terlambat else '0']

    with st.container(border=True):
        st.caption(st.session_state.get('sumber', ''))
        kiri, kanan = st.columns([3, 2], vertical_alignment='center')
        with kiri:
            ikon = ':material/schedule:' if terlambat else ':material/check_circle:'
            posisi = 'di atas' if terlambat else 'di bawah'
            (st.error if terlambat else st.success)(
                f'### {label}\nPeluang terlambat {peluang:.0%}, {posisi} threshold {THRESHOLD:.0%}.', icon=ikon)
        with kanan:
            st.metric('Peluang terlambat', f'{peluang:.0%}')
            st.progress(peluang)
            st.caption(f'Paket dianggap terlambat jika peluangnya {THRESHOLD:.0%} atau lebih.')
            if isian['berat_kg'] < BERAT_DATA_MIN:
                st.caption(f'Berat {teks_nilai("berat_kg", isian["berat_kg"])} dihitung sebagai '
                           f'{teks_nilai("berat_kg", BERAT_DATA_MIN)}, berat terkecil di data latih.')

    st.header('Apa yang paling menggeser peluang')
    selisih = sorted(((peluang - float(p), k) for p, k in zip(peluang_semua[1:], pembanding)),
                     key=lambda t: abs(t[0]), reverse=True)
    berarti = [(d, k) for d, k in selisih if abs(d) >= 0.02][:3]
    if berarti:
        for d, k in berarti:
            arah = 'menaikkan' if d > 0 else 'menurunkan'
            ikon = ':material/arrow_upward:' if d > 0 else ':material/arrow_downward:'
            nama = LABEL[k].split(' (')[0]
            st.markdown(f'{ikon} **{nama} {teks_nilai(k, isian[k])}** {arah} peluang terlambat '
                        f'sekitar **{abs(d) * 100:.0f} poin** dibanding nilai umumnya ({teks_nilai(k, UMUM[k])}).')
    else:
        st.markdown('Tidak ada satu data yang menggeser peluang lebih dari 2 poin dibanding nilai umumnya. '
                    'Peluang ini mendekati paket dengan data yang serba umum.')
    st.caption('Cara menghitung: setiap data diganti satu per satu ke nilai paling umum di data latih, '
               'lalu dilihat seberapa jauh peluang dari model berubah.')

# Batas model: selalu tampil, angka diambil dari metadata
st.header('Seberapa jauh tebakan ini bisa dipercaya')
uji = meta['metrik_uji']
st.markdown(
    f'- Kalau model menyebut **Terlambat**, sekitar **{uji["Precision"] * 100:.0f} dari 100** tebakan itu benar.\n'
    f'- Tapi dari 100 paket yang benar-benar terlambat, model hanya menangkap sekitar '
    f'**{uji["Recall"] * 100:.0f}**. Jadi hasil "Tepat waktu" belum tentu aman.\n'
    f'- Akurasi keseluruhan **{uji["Test Acc"]:.0%}**, sedangkan menebak "selalu terlambat" saja sudah '
    f'**{meta["baseline"]:.0%}**.'
)
st.caption(
    f'Model: {meta["model"]}, diuji pada data uji yang tidak dipakai saat training. Precision {uji["Precision"]:.2f}, '
    f'recall {uji["Recall"]:.2f}, ROC-AUC {uji["ROC-AUC"]:.2f}. Harga di dataset dalam dolar AS, jadi model '
    'memakai kategori harganya; padanan rupiah tiap kategori adalah asumsi tim. Data: E-Commerce Shipping Data '
    '([Kaggle](https://www.kaggle.com/datasets/prachi13/customer-analytics)). Tugas DATASCAPE Academy 2026.'
)
