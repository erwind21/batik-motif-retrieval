"""Uji logika tanpa TensorFlow/Streamlit: pencarian memakai fitur galeri sebagai kueri."""
import numpy as np
import batik_features as bf
from retrieval import load_gallery, summarize

G = load_gallery(); cal = G['cal']; a = G['cfg']['alpha_default']
rng = np.random.default_rng(0)
ok_self = 0; n = 200
for i in rng.choice(len(G['meta']), n, replace=False):
    r = bf.search(G['mobile'][i], G['lbp'][i], G['mobile'], G['lbp'], alpha=a, top_k=10)
    o, sc = r['Fusi']
    assert len(o) == 10 and (np.diff(sc) <= 1e-7).all()
    ok_self += int(o[0] == i)
    s = summarize(o, sc, G['meta'], cal)
    assert s['verdict'] == 'mirip' and s['top1_label'] == G['meta'].label.iloc[i]
print('top-1 = dirinya sendiri:', ok_self, '/', n)
# kueri acak: harus 'tidak_yakin'
q1 = bf.l2_normalize(rng.normal(size=1280)); q2 = bf.l2_normalize(rng.normal(size=54))
o, sc = bf.search(q1, q2, G['mobile'], G['lbp'], alpha=a, top_k=10)['Fusi']
print('kueri acak:', summarize(o, sc, G['meta'], cal)['verdict'], round(float(sc[0]), 3))
import pathlib
if pathlib.Path('thumbs').is_dir():
    print('thumbs ada untuk semua:', all((pathlib.Path('thumbs') / f'{x}.jpg').exists() for x in G['meta'].image_id))
else:
    print('folder thumbs tidak ada (tidak dibutuhkan untuk uji ini)')
