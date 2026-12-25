"""Lapisan tampilan: gaya (CSS) dan potongan HTML. Tanpa Streamlit dan tanpa TensorFlow, sehingga bisa diuji terpisah."""
import base64
import html
from pathlib import Path
from urllib.parse import quote

# Warna penanda motif. Dipakai konsisten di legenda, kartu hasil, dan bilah komposisi.
MOTIF_COLORS = {
    'Kawung': '#E3B64F',
    'Megamendung': '#C68FD0',
    'Parang': '#E0674A',
    'Sekarjagad': '#A8BF5C',
    'Truntum': '#6DBF9A',
}
DEFAULT_COLOR = '#C2B3A0'

# Pola kawung: empat elips yang bertemu di satu titik, diulang sebagai ubin.
_KAWUNG_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='56' height='56' viewBox='0 0 56 56' fill='none' "
    "stroke='#D6AE5B' stroke-opacity='.42' stroke-width='1.2'>"
    "<ellipse cx='28' cy='14' rx='7' ry='14'/><ellipse cx='28' cy='42' rx='7' ry='14'/>"
    "<ellipse cx='14' cy='28' rx='14' ry='7'/><ellipse cx='42' cy='28' rx='14' ry='7'/>"
    "<circle cx='28' cy='28' r='1.6' fill='#D6AE5B' stroke='none'/></svg>"
)
KAWUNG_URI = 'data:image/svg+xml,' + quote(_KAWUNG_SVG)

def _font_face(family, filename):
    """Font disertakan langsung (base64) agar tampilan tidak bergantung pada server font luar."""
    path = Path(__file__).resolve().parent / 'fonts' / filename
    if not path.exists():
        return ''
    b64 = base64.b64encode(path.read_bytes()).decode('ascii')
    return (f"@font-face{{ font-family:'{family}'; font-weight:300 900; font-display:swap; "
            f"src:url(data:font/woff2;base64,{b64}) format('woff2'); }}")


FONTS = (_font_face('Fraunces', 'fraunces-latin-wght-normal.woff2') + '\n'
         + _font_face('Figtree', 'figtree-latin-wght-normal.woff2'))

CSS = """
<style>
__FONTS__

:root{
  --sogan:#17100C; --sogan-2:#241A14; --sogan-3:#32241B;
  --mori:#F0E6D2; --kabut:#C2B3A0; --prada:#D6AE5B; --garis:rgba(214,174,91,.32);
  --serif:'Fraunces','Iowan Old Style',Georgia,serif; --sans:'Figtree',system-ui,-apple-system,'Segoe UI',sans-serif;
}
.stApp{ background:var(--sogan); color:var(--mori); font-family:var(--sans); }
.stApp [data-testid="stHeader"]{ background:transparent; }
.stApp footer{ visibility:hidden; }
.block-container{ max-width:1112px !important; padding-left:1rem !important; padding-right:1rem !important; padding-top:2.2rem !important; padding-bottom:4rem !important; }
.stApp p, .stApp li, .stApp label, .stApp button, .hero, .verdict, .grid, .motif-grid, .fakta, .kaki, .komposisi-ket{ font-family:var(--sans); }
.stApp a{ color:var(--prada); }
.stApp a:focus-visible,.stApp button:focus-visible{ outline:2px solid var(--mori); outline-offset:3px; }
.stApp h1,.stApp h2,.stApp h3{ font-family:var(--serif) !important; font-weight:600; color:var(--mori); letter-spacing:-.01em; }

/* Hero */
.hero{ display:grid; grid-template-columns:1.15fr .85fr; gap:2rem; align-items:stretch; margin-bottom:1.6rem; }
.hero-text h1{ font-size:clamp(2.3rem,5.2vw,3.7rem); line-height:1.04; margin:0 0 1rem 0; padding:0;
  background:linear-gradient(100deg,var(--mori) 0%,var(--mori) 42%,#F7DB92 50%,var(--mori) 58%,var(--mori) 100%);
  background-size:250% 100%; background-position:100% 0; -webkit-background-clip:text; background-clip:text;
  -webkit-text-fill-color:transparent; color:transparent; }
@media (prefers-reduced-motion:no-preference){ .hero-text h1{ animation:kilau 7s ease-in-out 1s infinite; } @keyframes kilau{ 0%,55%{ background-position:100% 0; } 100%{ background-position:-60% 0; } } }
.hero-text p.lead{ font-size:1.12rem; line-height:1.6; color:var(--kabut); max-width:34rem; margin:0 0 1.2rem 0; }
.legend{ display:flex; flex-wrap:wrap; gap:.5rem .9rem; margin:0 !important; padding:0 !important; list-style:none; }
.legend li{ margin:0 !important; padding:0 !important; display:flex; align-items:center; gap:.45rem; font-size:.93rem; color:var(--mori); }
.dot{ width:.7rem; height:.7rem; border-radius:50%; display:inline-block; flex:none; }
.hero-pola{
  min-height:236px; border:1px solid var(--garis);
  background-color:var(--sogan-2); background-image:url("__KAWUNG__"); background-size:56px 56px;
  position:relative; overflow:hidden; perspective:900px; display:flex; align-items:center; justify-content:center;
}
.hero-pola .prisma-wadah{ position:relative; width:116px; height:150px; transform-style:preserve-3d; transform:rotateX(-8deg); }
.hero-pola .lantai{ position:absolute; left:50%; bottom:14px; width:190px; height:34px; transform:translateX(-50%);
  background:radial-gradient(ellipse at center,rgba(214,174,91,.38) 0%,rgba(214,174,91,0) 70%); pointer-events:none; }
.hero-pola .prisma{ position:absolute; inset:0; transform-style:preserve-3d; transform:rotateY(-24deg); }
.hero-pola .sisi{ position:absolute; inset:0; backface-visibility:hidden; border:1px solid var(--garis); background:var(--sogan-3) center/cover no-repeat;
  display:flex; align-items:flex-end; }
.hero-pola .sisi span{ width:100%; padding:.25rem .4rem; font-size:.78rem; font-weight:600; background:rgba(23,16,12,.78); color:var(--mori); text-align:center; }
@media (prefers-reduced-motion:no-preference){
  .hero-pola{ animation:berjalan 16s linear infinite; }
  .hero-pola .prisma{ animation:putar 26s linear infinite; }
  .hero-pola .prisma-wadah{ animation:melayang 5s ease-in-out infinite; }
  @keyframes melayang{ 0%,100%{ transform:rotateX(-8deg) translateY(0); } 50%{ transform:rotateX(-8deg) translateY(-9px); } }
  @keyframes berjalan{ from{ background-position:0 0; } to{ background-position:56px 56px; } }
  @keyframes putar{ from{ transform:rotateY(0deg); } to{ transform:rotateY(-360deg); } }
}

/* Tab */
.stApp [data-baseweb="tab-list"]{ gap:1.6rem; border-bottom:1px solid var(--garis); }
.stApp [data-baseweb="tab"]{ background:transparent; padding:.7rem 0; font-family:var(--sans); font-weight:500; }
.stApp [data-baseweb="tab-highlight"]{ background:var(--prada) !important; }

/* Unggah dan kamera */
.stApp [data-testid="stCameraInput"]{ max-width:640px; }
.stApp [data-testid="stFileUploaderDropzone"]{
  background:var(--sogan-2); border:1px dashed var(--prada); border-radius:2px; padding:1.6rem;
}
.stApp [data-testid="stFileUploaderDropzone"] button{ border:1px solid var(--prada); color:var(--prada); background:transparent; border-radius:2px; }
.stApp [data-testid="stCameraInput"] > div{ border:1px solid var(--garis); border-radius:2px; }
.catatan{ color:var(--kabut); font-size:.9rem; margin:.4rem 0 .6rem 0; }

/* Hasil */
.stApp h2.bagian{ font-family:var(--serif); font-size:1.6rem !important; padding:0; font-weight:600; margin:2.2rem 0 .9rem 0; color:var(--mori); }
.verdict{ display:grid; grid-template-columns:1.2fr 1fr; gap:1.6rem 2.4rem; background:var(--sogan-2);
  border:1px solid var(--garis); border-left-width:5px; padding:1.5rem 1.6rem; margin-top:1.2rem; }
.verdict.v-mirip{ border-left-color:#6BB08F; } .verdict.v-sedang{ border-left-color:#D4AF5A; } .verdict.v-tidak_yakin{ border-left-color:#C4684A; }
.verdict h2{ font-size:clamp(1.5rem,3vw,2.05rem); line-height:1.15; margin:0 0 .6rem 0; padding:0; }
.verdict p{ margin:0; line-height:1.6; color:var(--kabut); }

/* Alat ukur skor */
.gauge-judul{ font-size:.92rem; color:var(--kabut); margin-bottom:1.5rem; }
.gauge{ position:relative; height:10px; display:flex; margin-top:1.6rem; }
.gauge .z{ height:100%; }
.gauge .z1{ width:40%; background:#7A3F2F; } .gauge .z2{ width:10%; background:#9C8236; } .gauge .z3{ width:50%; background:#3F7A62; }
.gauge .tanda{ position:absolute; top:-1.5rem; transform:translateX(-50%); font-weight:600; font-size:.95rem; color:var(--mori); white-space:nowrap; }
.gauge .jarum{ position:absolute; top:-6px; width:3px; height:22px; background:var(--mori); transform:translateX(-50%); }
.gauge-skala{ position:relative; height:1.2rem; margin-top:.5rem; font-size:.8rem; color:var(--kabut); }
.gauge-skala span{ position:absolute; white-space:nowrap; }
.gauge-skala .kiri{ transform:translateX(-100%); padding-right:.3rem; }
.gauge-skala .kanan{ padding-left:.3rem; }
.gauge-zona{ position:relative; height:1.2rem; font-size:.82rem; color:var(--kabut); margin-top:.25rem; }
.gauge-zona span{ position:absolute; transform:translateX(-50%); white-space:nowrap; }
@media (prefers-reduced-motion:no-preference){
  .gauge .jarum,.gauge .tanda{ animation:geser .9s cubic-bezier(.2,.7,.2,1) both; }
  @keyframes geser{ from{ left:0; } }
}

/* Komposisi sepuluh teratas */
.komposisi{ display:flex; height:12px; margin:1.1rem 0 .5rem 0; gap:2px; }
.komposisi i{ display:block; height:100%; }
.komposisi-ket{ color:var(--kabut); font-size:.92rem; }

/* Kartu hasil */
.stApp [data-testid="stHeaderActionElements"]{ display:none; }
.grid{ margin-bottom:1.4rem; display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:1rem; }
.grid{ perspective:1000px; grid-auto-flow:dense; }
.grid.hd{ grid-template-columns:repeat(7,1fr); }
.grid.hd .kartu.juara{ grid-column:span 2; grid-row:span 2; display:flex; flex-direction:column; }
.grid.hd .kartu.juara .foto{ aspect-ratio:auto; flex:1 1 auto; min-height:0; }
.grid.hd .kartu.juara .ket{ flex:none; }
.hiasan{ border:1px solid var(--garis); background:var(--sogan-2) url("__KAWUNG__") center/42px 42px; opacity:.85; }
.grid.hd .kartu.juara .nama{ font-size:1.25rem; font-family:var(--serif); }
.kartu.juara{ border-color:var(--prada); box-shadow:0 0 0 1px var(--prada), 0 0 26px rgba(214,174,91,.22); }
.kartu.juara .urut{ background:var(--prada); color:var(--sogan); border-color:var(--prada); }
@media (prefers-reduced-motion:no-preference){
  .kartu{ animation:tenun .7s cubic-bezier(.2,.7,.2,1) both; transform-origin:50% 0; }
  .kartu:nth-child(1){ animation-delay:.05s; } .kartu:nth-child(2){ animation-delay:.13s; } .kartu:nth-child(3){ animation-delay:.21s; }
  .kartu:nth-child(4){ animation-delay:.29s; } .kartu:nth-child(5){ animation-delay:.37s; } .kartu:nth-child(6){ animation-delay:.45s; }
  .kartu:nth-child(7){ animation-delay:.53s; } .kartu:nth-child(8){ animation-delay:.61s; } .kartu:nth-child(9){ animation-delay:.69s; }
  .kartu:nth-child(10){ animation-delay:.77s; }
  @keyframes tenun{ from{ opacity:0; transform:rotateX(-70deg) translateY(10px); } to{ opacity:1; transform:none; } }
}
.kartu{ background:var(--sogan-2); border:1px solid var(--garis); }
@media (hover:hover) and (prefers-reduced-motion:no-preference){
  .kartu{ transition:transform .3s cubic-bezier(.2,.7,.2,1), box-shadow .3s; }
  .kartu:hover{ transform:translateY(-6px) rotateX(5deg) rotateY(-5deg); box-shadow:0 14px 28px rgba(0,0,0,.55), 0 0 0 1px var(--prada); }
}
.kartu .foto{ position:relative; aspect-ratio:1/1; background:var(--sogan-3); overflow:hidden; }
.kartu .foto img{ width:100%; height:100%; object-fit:cover; display:block; image-rendering:auto; }
.kartu .kosong{ display:flex; align-items:center; justify-content:center; height:100%; padding:.5rem; text-align:center; font-size:.85rem; color:var(--kabut); }
.kartu .urut{ position:absolute; left:0; top:0; background:var(--sogan); color:var(--prada); font-family:var(--serif); font-weight:600;
  min-width:1.9rem; text-align:center; padding:.15rem .45rem; border-right:1px solid var(--garis); border-bottom:1px solid var(--garis); }
.kartu .ket{ padding:.65rem .75rem .8rem; }
.kartu .nama{ display:flex; align-items:center; gap:.45rem; font-weight:600; }
.kartu .skor{ color:var(--kabut); font-size:.88rem; margin-top:.15rem; }

/* Tentang motif */
.motif-grid{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:1.1rem; }
.motif{ background:var(--sogan-2); border:1px solid var(--garis); border-top-width:4px; padding:1.2rem 1.3rem 1.3rem; }
.motif h3{ margin:0 0 .5rem 0; font-size:1.5rem; }
.motif dl{ margin:0; }
.motif dt{ font-weight:600; margin-top:.7rem; }
.motif dd{ margin:.1rem 0 0 0; color:var(--kabut); line-height:1.55; }
.motif .sumber{ margin-top:.9rem; font-size:.92rem; }
.status{ display:inline-block; font-size:.82rem; color:var(--kabut); border:1px solid var(--garis); padding:.1rem .5rem; margin-bottom:.4rem; }

/* Tentang dan batasan */
.fakta{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:1px; background:var(--garis); border:1px solid var(--garis); margin:1rem 0 1.6rem; }
.fakta div{ background:var(--sogan-2); padding:1rem 1.1rem; }
.fakta b{ display:block; font-family:var(--serif); font-size:1.6rem; font-weight:600; color:var(--mori); }
.fakta span{ color:var(--kabut); font-size:.92rem; }
.kaki{ margin-top:3rem; padding-top:1.2rem; border-top:1px solid var(--garis); color:var(--kabut); font-size:.88rem; line-height:1.6; }

@media (max-width:1000px){ .grid.hd{ grid-template-columns:repeat(4,1fr); } .hiasan{ display:none; } }
@media (max-width:760px){
  .hero{ grid-template-columns:1fr; } .hero-pola{ min-height:236px; order:-1; }
  .verdict{ grid-template-columns:1fr; }
  .grid{ grid-template-columns:repeat(2,1fr); }
  .grid.hd{ grid-template-columns:repeat(2,1fr); }
  .grid.hd .kartu.juara{ grid-column:span 2; grid-row:span 1; }
  .grid.hd .kartu.juara .foto{ aspect-ratio:1/1; flex:none; }
}
</style>
""".replace('__KAWUNG__', KAWUNG_URI).replace('__FONTS__', FONTS)


def fmt(x, n=3):
    """Angka dengan koma desimal, sesuai penulisan Indonesia."""
    return f'{float(x):.{n}f}'.replace('.', ',')


def _color(label):
    return MOTIF_COLORS.get(label, DEFAULT_COLOR)


def _e(text):
    return html.escape(str(text), quote=True)


def _prism_html(faces):
    """Prisma 3D dengan satu sisi per motif. faces: daftar (label, jpg bytes atau None). Perlu minimal 3 sisi."""
    import math
    n = len(faces)
    if n < 3:
        return ''
    width = 116
    radius = width / (2 * math.tan(math.pi / n))
    sides = []
    for i, (label, jpg) in enumerate(faces):
        bg = ''
        if jpg:
            bg = f"background-image:url(data:image/jpeg;base64,{base64.b64encode(jpg).decode('ascii')});"
        sides.append(
            f'<div class="sisi" style="{bg}transform:rotateY({i * 360 / n:.2f}deg) translateZ({radius:.1f}px)">'
            f'<span>{_e(label)}</span></div>'
        )
    return '<div class="lantai"></div><div class="prisma-wadah"><div class="prisma">' + ''.join(sides) + '</div></div>'


def hero_html(classes, faces=None):
    chips = ''.join(
        f'<li><span class="dot" style="background:{_color(c)}"></span>{_e(c)}</li>' for c in classes
    )
    return (
        '<div class="hero"><div class="hero-text">'
        '<h1>Pencari Motif Batik</h1>'
        '<p class="lead">Unggah foto kain batik. Aplikasi menampilkan sepuluh citra galeri yang paling mirip '
        'dan menilai seberapa yakin hasilnya.</p>'
        f'<ul class="legend">{chips}</ul></div>'
        '<div class="hero-pola" role="img" aria-label="Prisma tiga dimensi berputar dengan lima motif batik">'
        + _prism_html(faces or []) + '</div></div>'
    )


def gauge_html(score, cal):
    """Skala skor 0,50 sampai 1,00 dengan dua ambang hasil kalibrasi. Skor di luar rentang ditempel di tepi."""
    lo, hi = 0.5, 1.0
    t1, t2 = cal['ambang_tidak_yakin'], cal['ambang_cukup_mirip']
    pos = lambda v: max(0.0, min(100.0, (v - lo) / (hi - lo) * 100))
    z1, z2 = pos(t1), pos(t2) - pos(t1)
    return (
        '<div class="gauge-judul">Posisi skor pada skala kemiripan</div>'
        '<div class="gauge">'
        f'<div class="z z1" style="width:{z1:.1f}%"></div><div class="z z2" style="width:{z2:.1f}%"></div>'
        f'<div class="z z3" style="width:{100 - z1 - z2:.1f}%"></div>'
        f'<div class="tanda" style="left:{max(7.0, min(93.0, pos(score))):.1f}%">{fmt(score)}</div>'
        f'<div class="jarum" style="left:{pos(score):.1f}%"></div></div>'
        '<div class="gauge-skala">'
        f'<span class="kiri" style="left:{pos(t1):.1f}%">{fmt(t1, 2)}</span>'
        f'<span class="kanan" style="left:{pos(t2):.1f}%">{fmt(t2, 2)}</span></div>'
        f'<div class="gauge-zona"><span style="left:{pos(t1) / 2:.1f}%">tidak yakin</span>'
        f'<span style="left:{(pos(t1) + pos(t2)) / 2:.1f}%">sedang</span>'
        f'<span style="left:{(pos(t2) + 100) / 2:.1f}%">mirip</span></div>'
    )


def verdict_html(s, cal):
    label, score, v = s['top1_label'], s['top1_score'], s['verdict']
    total = sum(s['votes'].values())
    n_top = s['votes'].get(label, 0)
    if v == 'mirip':
        head = f'Paling mirip dengan motif {label}'
        body = f'Skor kemiripan {fmt(score)}. {n_top} dari {total} citra terdekat bermotif {label}.'
    elif v == 'sedang':
        head = f'Kemiripan sedang, terdekat motif {label}'
        body = (f'Skor {fmt(score)}. Anggap ini sebagai petunjuk, bukan jawaban pasti. '
                f'{n_top} dari {total} citra terdekat bermotif {label}.')
    else:
        head = 'Belum bisa dipastikan'
        body = (f'Skor teratas {fmt(score)} berada di bawah ambang {fmt(cal["ambang_tidak_yakin"], 2)}. '
                'Foto ini mungkin bukan salah satu dari lima motif, atau kualitas fotonya kurang cocok. '
                f'Motif terdekat di galeri: {label}.')
    return (
        f'<div class="verdict v-{v}"><div><h2>{_e(head)}</h2><p>{_e(body)}</p></div>'
        f'<div>{gauge_html(score, cal)}</div></div>'
    )


def votes_html(votes):
    total = sum(votes.values()) or 1
    segs = ''.join(
        f'<i style="flex:{n};background:{_color(k)}" title="{_e(k)} {n}"></i>' for k, n in votes.items()
    )
    ket = ', '.join(f'{_e(k)} {n}' for k, n in votes.items())
    return (
        '<div class="komposisi" role="img" aria-label="Komposisi motif pada sepuluh citra teratas">'
        f'{segs}</div><div class="komposisi-ket">Komposisi sepuluh teratas: {ket}. '
        'Skor adalah kemiripan kosinus terfusi, bukan probabilitas.</div>'
    )


def cards_html(rows, hd=False):
    """rows: daftar dict(rank, label, score, jpg) dengan jpg berupa bytes atau None."""
    out = []
    for r in rows:
        if r.get('jpg'):
            b64 = base64.b64encode(r['jpg']).decode('ascii')
            img = f'<img alt="Citra galeri motif {_e(r["label"])}" src="data:image/jpeg;base64,{b64}">'
        else:
            img = '<div class="kosong">gambar tidak tersedia</div>'
        out.append(
            f'<div class="kartu{" juara" if int(r["rank"]) == 1 else ""}"><div class="foto">' + img + f'<div class="urut">{int(r["rank"])}</div></div>'
            f'<div class="ket"><div class="nama"><span class="dot" style="background:{_color(r["label"])}"></span>'
            f'{_e(r["label"])}</div><div class="skor">skor {fmt(r["score"])}</div></div></div>'
        )
    if hd and len(rows) == 10:      # tujuh kolom x dua baris menyisakan satu petak: isi dengan ornamen
        out.append('<div class="hiasan" aria-hidden="true"></div>')
    return f'<div class="grid{" hd" if hd else ""}">' + ''.join(out) + '</div>'


def motif_cards_html(classes, info):
    cards = []
    for name in classes:
        c = info.get(name)
        if not c:
            continue
        links = ' &nbsp; '.join(
            f'<a href="{_e(u)}" target="_blank" rel="noopener noreferrer">Sumber {i + 1}</a>'
            for i, u in enumerate(c['sumber'])
        )
        cards.append(
            f'<div class="motif" style="border-top-color:{_color(name)}"><span class="status">belum ditinjau pakar</span>'
            f'<h3>{_e(name)}</h3><dl>'
            f'<dt>Daerah</dt><dd>{_e(c["daerah"])}</dd>'
            f'<dt>Ciri visual</dt><dd>{_e(c["ciri_visual"])}</dd>'
            f'<dt>Makna menurut sejumlah sumber</dt><dd>{_e(c["makna"])}</dd>'
            f'<dt>Catatan</dt><dd>{_e(c["catatan"])}</dd></dl>'
            f'<div class="sumber">{links}</div></div>'
        )
    return '<div class="motif-grid">' + ''.join(cards) + '</div>'


def facts_html(items):
    """items: daftar (angka, keterangan)."""
    cells = ''.join(f'<div><b>{_e(a)}</b><span>{_e(k)}</span></div>' for a, k in items)
    return f'<div class="fakta">{cells}</div>'


FOOTER = (
    '<div class="kaki">Galeri berasal dari dataset Putra dan Zamzami, <i>Batik Kawung, Megamendung, Parang, Sekarjagad, '
    'and Truntum Image Dataset</i> (Mendeley Data, DOI 10.17632/5hp2dg7n3m.1, lisensi CC BY 4.0). Gambar mini diperkecil.<br>'
    'Dikembangkan oleh Kelvin Pratama dan Erwin Dinata, Informatika, Universitas Muhammadiyah Malang.</div>'
)
