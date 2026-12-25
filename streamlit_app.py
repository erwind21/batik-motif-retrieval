"""Aplikasi pencarian kemiripan motif batik (LBP + MobileNetV2, fusi skor kosinus)."""
import io
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError

import batik_features as bf
import ui
from retrieval import load_gallery, summarize

ROOT = Path(__file__).resolve().parent
THUMBS = ROOT / 'thumbs'
THUMBS_ZIP = ROOT / 'data' / 'thumbs.zip'
MAX_BYTES = 10 * 1024 * 1024
MIN_SIDE = 64            # di bawah ini fitur tekstur tidak bermakna
MAX_PIXELS = 60_000_000  # batas pengaman terhadap gambar berukuran ekstrem
Image.MAX_IMAGE_PIXELS = MAX_PIXELS

st.set_page_config(page_title='Pencari Motif Batik', page_icon='🧵', layout='wide')
st.markdown(ui.CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner=False)
def _thumb_index():
    """Peta nama gambar -> (zip, nama di dalam zip). Membaca data/thumbs.zip (128 px) dan, bila ada,
    thumbs_hd_*.zip (256 px) di folder utama atau data/. Versi HD menimpa versi kecil."""
    index, hd = {}, False
    hd_files = sorted(set(ROOT.glob('thumbs_hd_*.zip')) | set((ROOT / 'data').glob('thumbs_hd_*.zip')))
    for path in ([THUMBS_ZIP] if THUMBS_ZIP.exists() else []) + hd_files:
        try:
            z = zipfile.ZipFile(path)
        except (zipfile.BadZipFile, OSError):   # unggahan terpotong: lewati, pakai gambar lain
            continue
        for member in z.namelist():
            if member.endswith('.jpg'):
                index[member.rsplit('/', 1)[-1]] = (z, member)
        hd = hd or path in hd_files
    return index, hd


def thumb_bytes(image_id):
    """Gambar mini galeri sebagai bytes, atau None bila tidak ada."""
    entry = _thumb_index()[0].get(f'{image_id}.jpg')
    if entry:
        return entry[0].read(entry[1])
    path = THUMBS / f'{image_id}.jpg'
    return path.read_bytes() if path.exists() else None


@st.cache_resource(show_spinner=False)
def get_gallery():
    return load_gallery()


@st.cache_resource(show_spinner=False)
def get_extractor():
    return bf.load_mobilenet()


def read_image(raw):
    """Membuka dan memeriksa foto. Mengembalikan (gambar, pesan_galat); salah satunya None."""
    if not raw:
        return None, 'Berkas kosong. Pilih foto lain.'
    if len(raw) > MAX_BYTES:
        return None, 'Berkas lebih dari 10 MB. Kecilkan foto lalu coba lagi.'
    try:
        image = Image.open(io.BytesIO(raw))
        if image.size[0] * image.size[1] > MAX_PIXELS:
            return None, 'Dimensi foto terlalu besar. Kecilkan resolusinya lalu coba lagi.'
        image = ImageOps.exif_transpose(image).convert('RGB')   # foto ponsel sering tersimpan miring
    except Image.DecompressionBombError:
        return None, 'Dimensi foto terlalu besar. Kecilkan resolusinya lalu coba lagi.'
    except (UnidentifiedImageError, OSError, ValueError):
        return None, 'Berkas tidak dapat dibaca sebagai gambar. Gunakan JPG atau PNG.'
    if min(image.size) < MIN_SIDE:
        return None, f'Foto terlalu kecil ({image.size[0]}x{image.size[1]} piksel). Gunakan foto dengan sisi terpendek minimal {MIN_SIDE} piksel.'
    return image, None


try:
    G = get_gallery()
except (OSError, ValueError, KeyError) as exc:
    st.error('Data galeri tidak dapat dimuat, jadi pencarian belum bisa dipakai. '
             'Segarkan halaman; bila masih gagal, hubungi pengembang.')
    st.caption(f'Rincian teknis: {type(exc).__name__}')
    st.stop()

CAL = G['cal']
CLASSES = G['cfg']['classes']
ALPHA = G['cfg']['alpha_default']
GALLERY_N = f"{G['cfg']['gallery_size']:,}".replace(',', '.')

@st.cache_resource(show_spinner=False)
def hero_faces():
    """Satu citra galeri per motif untuk sisi prisma. Motif tanpa gambar mini tetap muncul sebagai blok polos."""
    faces = []
    for name in CLASSES:
        ids = G['meta'].image_id[G['meta'].label == name]
        faces.append((name, thumb_bytes(ids.iloc[0]) if len(ids) else None))
    return faces


st.markdown(ui.hero_html(CLASSES, hero_faces()), unsafe_allow_html=True)
tab_cari, tab_motif, tab_tentang = st.tabs(['Cari', 'Tentang motif', 'Tentang dan batasan'])

with tab_cari:
    source = st.radio('Sumber foto', ['Unggah berkas', 'Kamera'], horizontal=True)
    if source == 'Unggah berkas':
        file = st.file_uploader('Foto batik (JPG atau PNG, maksimal 10 MB)', type=['jpg', 'jpeg', 'png'])
    else:
        st.markdown('<p class="catatan">Di ponsel, kamera depan aktif lebih dulu. Ketuk ikon putar di pojok gambar '
                    'untuk pindah ke kamera belakang.</p>', unsafe_allow_html=True)
        file = st.camera_input('Ambil foto kain batik', resolution='720p')
    st.markdown('<p class="catatan">Foto diproses di memori untuk satu pencarian dan tidak disimpan oleh aplikasi. '
                'Hasil terbaik: foto kain yang memenuhi bingkai, cahaya merata, tanpa lipatan.</p>', unsafe_allow_html=True)

    if file is None:
        st.markdown('<p class="catatan">Belum ada foto. '
                    + ('Ambil' if source == 'Kamera' else 'Unggah') + ' satu foto untuk memulai pencarian.</p>', unsafe_allow_html=True)
    else:
        image, problem = read_image(file.getvalue())
        if problem:
            st.error(problem)
        else:
            result = None
            left, right = st.columns([1, 2], gap='large')
            with left:
                st.image(image, caption='Foto Anda', width='stretch')
            with right:
                try:
                    with st.status('Memproses foto', expanded=True) as status:
                        st.write('Menyiapkan model. Pencarian pertama bisa memakan 1 sampai 3 menit.')
                        extract = get_extractor()
                        st.write('Menghitung fitur tekstur dan fitur citra.')
                        fm, fl = bf.query_features(image, extract)
                        st.write('Mencari 10 citra galeri terdekat.')
                        result = bf.search(fm, fl, G['mobile'], G['lbp'], alpha=ALPHA, top_k=10)
                        status.update(label='Pencarian selesai', state='complete', expanded=False)
                except Exception as exc:  # model gagal dimuat, memori habis, dan sebagainya
                    st.error('Pencarian gagal diproses. Coba lagi dalam beberapa saat dengan foto yang lebih kecil. '
                             'Bila terus gagal, hubungi pengembang.')
                    st.caption(f'Rincian teknis: {type(exc).__name__}')
                    result = None
                if result is not None:
                    order, scores = result['Fusi']
                    s = summarize(order, scores, G['meta'], CAL)
                    st.markdown(ui.verdict_html(s, CAL), unsafe_allow_html=True)
                    st.markdown(ui.votes_html(s['votes']), unsafe_allow_html=True)

            if result is not None:
                st.markdown('<h2 class="bagian">Sepuluh citra paling mirip</h2>', unsafe_allow_html=True)
                rows = []
                for rank, (idx, sc) in enumerate(zip(order, scores), start=1):
                    row = G['meta'].iloc[int(idx)]
                    rows.append({'rank': rank, 'label': row.label, 'score': float(sc), 'jpg': thumb_bytes(row.image_id)})
                st.markdown(ui.cards_html(rows, hd=_thumb_index()[1]), unsafe_allow_html=True)

                with st.expander('Bandingkan tiga metode pada foto ini'):
                    frame = []
                    for name in ('LBP', 'MobileNetV2', 'Fusi'):
                        o, sc = result[name]
                        labels = G['meta'].label.values[o]
                        counts = pd.Series(labels).value_counts()
                        frame.append({'Metode': name, 'Citra teratas': labels[0],
                                      'Motif pada 10 teratas': ', '.join(f'{k} {n}' for k, n in counts.items()),
                                      'Skor teratas': ui.fmt(sc[0])})
                    st.table(pd.DataFrame(frame).set_index('Metode'))
                    st.markdown('<p class="catatan">Skor antarmetode tidak bisa dibandingkan langsung. Pada LBP, dua citra yang '
                                'berbeda motif pun umumnya mendapat skor sekitar 0,96, sehingga 0,99 belum tentu berarti motifnya sama. '
                                f'Hasil akhir memakai Fusi: {ui.fmt(ALPHA, 1)} MobileNetV2 dan {ui.fmt(1 - ALPHA, 1)} LBP.</p>',
                                unsafe_allow_html=True)

with tab_motif:
    st.markdown('<p class="catatan" style="margin-bottom:1rem">Ringkasan dari sumber publik. <b>Belum ditinjau pakar batik.</b> '
                'Asal-usul dan makna batik sering memiliki lebih dari satu tafsir; bacalah sumbernya.</p>', unsafe_allow_html=True)
    st.markdown(ui.motif_cards_html(CLASSES, G['info']), unsafe_allow_html=True)

with tab_tentang:
    st.markdown(ui.facts_html([
        (GALLERY_N, 'citra unik di galeri, lima motif'),
        (ui.fmt(CAL['auroc_gabungan'], 2), 'AUROC pembeda motif dikenal dan tidak dikenal'),
        (f"{ui.fmt(CAL['ambang_tidak_yakin'], 2)} dan {ui.fmt(CAL['ambang_cukup_mirip'], 2)}", 'ambang tidak yakin dan cukup mirip'),
        ('sekitar 86%', 'ketepatan peringkat pertama pada data uji dataset'),
    ]), unsafe_allow_html=True)
    st.markdown(f"""
### Cara kerja
Setiap foto diubah menjadi dua vektor: tekstur LBP (54 dimensi) dan fitur MobileNetV2 beku (1.280 dimensi).
Skor akhir = {ui.fmt(ALPHA, 1)} × kemiripan MobileNetV2 + {ui.fmt(1 - ALPHA, 1)} × kemiripan LBP.
Galeri berisi {GALLERY_N} citra unik dari dataset publik lima motif (Putra dan Zamzami).

### Ambang "tidak yakin"
Dikalibrasi dengan uji *leave-one-class-out*: satu motif dikeluarkan dari galeri lalu dicari.
Dengan ambang {ui.fmt(CAL['ambang_tidak_yakin'], 2)}, {CAL['dalam_distribusi_lolos_tidak_yakin'] * 100:.0f}% citra motif yang ada di galeri lolos,
dan {CAL['luar_distribusi_lolos_tidak_yakin'] * 100:.0f}% citra motif yang tidak ada di galeri tetap lolos (sisanya tertangkap).
Ambang ini dihitung dari citra dataset sendiri, bukan dari foto kamera, sehingga foto ponsel cenderung mendapat skor lebih rendah.

### Batasan
- Hanya lima motif. Batik lain tetap dicocokkan ke motif terdekat; peringatan "tidak yakin" hanya membantu sebagian.
- Skor kemiripan bukan probabilitas dan bukan penentu keaslian atau asal-usul kain.
- Label dataset belum ditinjau ahli batik. Foto dengan pencahayaan, sudut, atau komposisi berbeda dari dataset dapat memberi hasil kurang tepat.
- Angka ketepatan sekitar 86% berasal dari data uji dataset yang sama dan tidak dijamin pada foto lapangan.
""")

st.markdown(ui.FOOTER, unsafe_allow_html=True)
