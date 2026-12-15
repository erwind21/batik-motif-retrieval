"""Kalibrasi ambang 'tidak yakin' dari fitur galeri (tanpa TensorFlow).

Pertanyaan: seberapa tinggi skor fusi teratas untuk motif yang ADA di galeri,
dibanding motif yang sengaja DIKELUARKAN dari galeri (leave-one-class-out)?
  - dalam-distribusi: citra kelas lain dicari pada galeri tanpa kelas yang dikeluarkan, tanpa dirinya sendiri
  - luar-distribusi : citra kelas yang dikeluarkan dicari pada galeri tanpa kelas itu
Hasil ditulis ke data/calibration.json dan results/kalibrasi_ambang.csv.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get('BATIK_DATA', ROOT / 'data'))   # di Code Ocean: /data
OUT = Path(os.environ.get('BATIK_OUT', ROOT))   # di Code Ocean: /results


def auroc(pos, neg):
    r = rankdata(np.concatenate([pos, neg]))
    n1, n0 = len(pos), len(neg)
    return float((r[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def main():
    cfg = json.loads((DATA / 'config.json').read_text(encoding='utf-8'))
    alpha = float(cfg['alpha_default'])
    M = np.load(DATA / 'gallery_mobile.npy'); L = np.load(DATA / 'gallery_lbp.npy')
    y = pd.read_csv(DATA / 'gallery_meta.csv').label.values
    S = alpha * (M @ M.T) + (1 - alpha) * (L @ L.T)
    np.fill_diagonal(S, -9.0)
    top1 = lambda sub: sub.max(axis=1)

    ind, ood, rows = [], [], []
    for c in cfg['classes']:
        q = np.where(y == c)[0]; g = np.where(y != c)[0]
        o = top1(S[np.ix_(q, g)]); i = top1(S[np.ix_(g, g)])
        ood.append(o); ind.append(i)
        rows.append({'kelas_dikeluarkan': c, 'n_ood': len(q), 'top1_ood_rata2': o.mean(), 'top1_dalam_rata2': i.mean(), 'AUROC': auroc(i, o)})
    ind = np.concatenate(ind); ood = np.concatenate(ood)
    table = pd.DataFrame(rows)
    grid = []
    for t in np.round(np.arange(0.50, 0.86, 0.05), 2):
        grid.append({'ambang': float(t), 'dalam_distribusi_diterima': float((ind >= t).mean()), 'luar_distribusi_diterima': float((ood >= t).mean())})
    grid = pd.DataFrame(grid)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'results').mkdir(parents=True, exist_ok=True) if OUT == ROOT else None
    rdir = OUT / 'results' if OUT == ROOT else OUT
    table.round(4).to_csv(rdir / 'kalibrasi_per_kelas.csv', index=False)
    grid.round(4).to_csv(rdir / 'kalibrasi_ambang.csv', index=False)

    low, high = 0.70, 0.75   # dipilih dari tabel: ~95% dan ~87% motif dikenal lolos
    out = {
        'alpha': alpha,
        'ambang_tidak_yakin': low,
        'ambang_cukup_mirip': high,
        'dalam_distribusi_lolos_tidak_yakin': float((ind >= low).mean()),
        'luar_distribusi_lolos_tidak_yakin': float((ood >= low).mean()),
        'dalam_distribusi_lolos_cukup_mirip': float((ind >= high).mean()),
        'luar_distribusi_lolos_cukup_mirip': float((ood >= high).mean()),
        'auroc_gabungan': auroc(ind, ood),
        'auroc_per_kelas': {r['kelas_dikeluarkan']: round(r['AUROC'], 4) for r in rows},
        'n_dalam': int(len(ind)), 'n_luar': int(len(ood)),
        'catatan': 'Dihitung dari citra dataset sendiri. Foto kamera pengguna cenderung lebih rendah skornya, sehingga ambang ini tidak menjamin ketepatan pada foto lapangan.',
    }
    ((ROOT / 'data' if OUT == ROOT else OUT) / 'calibration.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    print(grid.round(3).to_string(index=False)); print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
