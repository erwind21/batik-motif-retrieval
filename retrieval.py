"""Logika pencarian dan penilaian keyakinan (tanpa Streamlit dan tanpa TensorFlow)."""
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get('BATIK_DATA', ROOT / 'data'))   # di Code Ocean: /data


def load_gallery():
    cfg = json.loads((DATA / 'config.json').read_text(encoding='utf-8'))
    cal = json.loads((DATA / 'calibration.json').read_text(encoding='utf-8'))
    info = json.loads((DATA / 'motif_info.json').read_text(encoding='utf-8'))
    meta = pd.read_csv(DATA / 'gallery_meta.csv')
    return {
        'cfg': cfg, 'cal': cal, 'info': info, 'meta': meta,
        'mobile': np.load(DATA / 'gallery_mobile.npy'), 'lbp': np.load(DATA / 'gallery_lbp.npy'),
    }


def verdict(top1_score, cal):
    """Tiga tingkat keyakinan berdasarkan skor fusi teratas dan ambang hasil kalibrasi."""
    if top1_score >= cal['ambang_cukup_mirip']:
        return 'mirip'
    if top1_score >= cal['ambang_tidak_yakin']:
        return 'sedang'
    return 'tidak_yakin'


def summarize(order, scores, meta, cal):
    labels = meta.label.values[order]
    votes = Counter(labels.tolist())
    return {
        'top1_label': str(labels[0]),
        'top1_score': float(scores[0]),
        'verdict': verdict(float(scores[0]), cal),
        'votes': dict(votes.most_common()),
    }
