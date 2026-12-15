"""Aplikasi pencarian kemiripan motif batik (LBP + MobileNetV2, fusi skor kosinus)."""
import io
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, UnidentifiedImageError

import batik_features as bf
from retrieval import load_gallery, summarize

ROOT = Path(__file__).resolve().parent
THUMBS = ROOT / 'thumbs'
THUMBS_ZIP = ROOT / 'data' / 'thumbs.zip'


@st.cache_resource
def _thumb_zip():
    import zipfile
    return zipfile.ZipFile(THUMBS_ZIP) if THUMBS_ZIP.exists() else None


def thumb_bytes(image_id):
    """Gambar mini dari data/thumbs.zip (satu berkas, mudah diunggah ke GitHub) atau folder thumbs/."""
    z = _thumb_zip()
    name = f'{image_id}.jpg'
    if z is not None and name in z.namelist():
        return z.read(name)
    path = THUMBS / name
    return path.read_bytes() if path.exists() else None
MAX_BYTES = 10 * 1024 * 1024

st.set_page_config(page_title='Pencari Motif Batik', page_icon='🔍', layout='centered')


@st.cache_resource(show_spinner=False)
def get_gallery():
    return load_gallery()


@st.cache_resource(show_spinner=False)
def get_extractor():
    return bf.load_mobilenet()


G = get_gallery()
CAL = G['cal']
CLASSES = G['cfg']['classes']

st.title('Pencari Motif Batik')
st.caption('Unggah foto kain batik. Aplikasi mencari 10 citra paling mirip dari galeri lima motif: '
           + ', '.join(CLASSES) + '.')

tab_cari, tab_motif, tab_tentang = st.tabs(['Cari', 'Tentang motif', 'Tentang dan batasan'])

with tab_cari:
    source = st.radio('Sumber foto', ['Unggah berkas', 'Kamera'], horizontal=True, label_visibility='collapsed')
    if source == 'Unggah berkas':
        file = st.file_uploader('Foto batik (JPG atau PNG, maksimal 10 MB)', type=['jpg', 'jpeg', 'png'])
    else:
        file = st.camera_input('Ambil foto kain batik')
    st.caption('Foto diproses di memori untuk satu pencarian dan tidak disimpan oleh aplikasi.')

    if file is not None:
        raw = file.getvalue()
        if len(raw) > MAX_BYTES:
            st.error('Berkas lebih dari 10 MB. Kecilkan foto lalu coba lagi.')
            st.stop()
        try:
            image = Image.open(io.BytesIO(raw)); image.load()
        except (UnidentifiedImageError, OSError):
            st.error('Berkas tidak dapat dibaca sebagai gambar.')
            st.stop()

        st.image(image, caption='Foto Anda', use_container_width=True)
        with st.spinner('Menghitung kemiripan…'):
            extract = get_extractor()
            fm, fl = bf.query_features(image, extract)
            result = bf.search(fm, fl, G['mobile'], G['lbp'], alpha=G['cfg']['alpha_default'], top_k=10)
        order, scores = result['Fusi']
        s = summarize(order, scores, G['meta'], CAL)

        if s['verdict'] == 'mirip':
            st.success(f"Paling mirip dengan motif **{s['top1_label']}** (skor kemiripan {s['top1_score']:.3f}).")
        elif s['verdict'] == 'sedang':
            st.warning(f"Kemiripan sedang. Terdekat: **{s['top1_label']}** (skor {s['top1_score']:.3f}). "
                       'Anggap sebagai petunjuk, bukan jawaban pasti.')
        else:
            st.error(f"**Tidak yakin.** Skor teratas {s['top1_score']:.3f} berada di bawah ambang {CAL['ambang_tidak_yakin']:.2f}. "
                     'Foto ini mungkin bukan salah satu dari lima motif, atau kualitas fotonya kurang cocok. '
                     f"Motif terdekat di galeri: {s['top1_label']}.")
        st.caption('Skor adalah kemiripan kosinus terfusi, bukan probabilitas. '
                   'Komposisi 10 hasil teratas: ' + ', '.join(f'{k} {v}' for k, v in s['votes'].items()) + '.')

        st.subheader('10 citra paling mirip')
        cols = st.columns(5)
        for rank, (idx, sc) in enumerate(zip(order, scores), start=1):
            row = G['meta'].iloc[int(idx)]
            with cols[(rank - 1) % 5]:
                img = thumb_bytes(row.image_id)
                if img is not None:
                    st.image(img, use_container_width=True)
                st.caption(f'{rank}. {row.label}  \nskor {sc:.3f}')

        with st.expander('Bandingkan tiga metode pada foto ini'):
            frame = []
            for name in ('LBP', 'MobileNetV2', 'Fusi'):
                o, sc = result[name]
                frame.append({'Metode': name, 'Terdekat': G['meta'].label.values[int(o[0])], 'Skor': round(float(sc[0]), 3)})
            st.table(pd.DataFrame(frame))

with tab_motif:
    st.write('Ringkasan dari sumber publik. **Belum ditinjau pakar batik.** Asal-usul dan makna batik sering '
             'memiliki lebih dari satu tafsir; bacalah sumbernya.')
    for name in CLASSES:
        card = G['info'].get(name)
        if not card:
            continue
        with st.expander(name):
            st.markdown(f"**Daerah:** {card['daerah']}  \n**Ciri visual:** {card['ciri_visual']}  \n**Makna menurut sejumlah sumber:** {card['makna']}")
            st.caption(card['catatan'])
            st.markdown('Sumber: ' + ' · '.join(f'[{i + 1}]({u})' for i, u in enumerate(card['sumber'])))

with tab_tentang:
    st.markdown(f"""
**Cara kerja.** Setiap foto diubah menjadi dua vektor: tekstur LBP (54 dimensi) dan fitur MobileNetV2 beku (1.280 dimensi).
Skor akhir = {G['cfg']['alpha_default']:.1f} × kemiripan MobileNetV2 + {1 - G['cfg']['alpha_default']:.1f} × kemiripan LBP.
Galeri berisi {G['cfg']['gallery_size']:,} citra unik dari dataset publik lima motif (Putra dan Zamzami).

**Ambang "tidak yakin".** Dikalibrasi dengan uji *leave-one-class-out*: satu motif dikeluarkan dari galeri lalu dicari.
Dengan ambang {CAL['ambang_tidak_yakin']:.2f}, {CAL['dalam_distribusi_lolos_tidak_yakin']*100:.0f}% citra motif yang ada di galeri lolos,
dan {CAL['luar_distribusi_lolos_tidak_yakin']*100:.0f}% citra motif yang tidak ada di galeri tetap lolos (artinya sisanya tertangkap).
AUROC gabungan {CAL['auroc_gabungan']:.2f}. Ambang ini dihitung dari citra dataset sendiri, bukan dari foto kamera.

**Batasan.**
- Hanya lima motif. Batik lain akan tetap dicocokkan ke motif terdekat; peringatan "tidak yakin" hanya membantu sebagian.
- Skor kemiripan bukan probabilitas dan bukan penentu keaslian atau asal-usul kain.
- Label dataset belum ditinjau ahli batik. Foto dengan pencahayaan, sudut, atau komposisi berbeda dari dataset dapat memberi hasil kurang tepat.
- Pada eksperimen, ketepatan peringkat pertama sekitar 86% pada data uji dataset yang sama; angka ini tidak dijamin pada foto lapangan.

Sumber galeri: Putra dan Zamzami, *Batik Kawung, Megamendung, Parang, Sekarjagad, and Truntum Image Dataset*, Mendeley Data, DOI 10.17632/5hp2dg7n3m.1 (CC BY 4.0); gambar mini diperkecil.

Kode dan data: lihat README. Pengembang: Kelvin Pratama dan Erwin Dinata, Informatika UMM.
""")
