"""Uji lapisan tampilan: semua potongan HTML terbentuk, teks berbahaya di-escape, tepi data tidak membuat galat."""
import json
import pathlib

import ui

ROOT = pathlib.Path(__file__).resolve().parent
cal = json.loads((ROOT / 'data' / 'calibration.json').read_text(encoding='utf-8'))
info = json.loads((ROOT / 'data' / 'motif_info.json').read_text(encoding='utf-8'))
classes = ['Kawung', 'Megamendung', 'Parang', 'Sekarjagad', 'Truntum']

assert ui.fmt(0.8123) == '0,812' and ui.fmt(0.7, 2) == '0,70'
assert '<style>' in ui.CSS and 'data:image/svg+xml' in ui.CSS and '__KAWUNG__' not in ui.CSS

for v, score in (('mirip', 0.83), ('sedang', 0.72), ('tidak_yakin', 0.41)):
    out = ui.verdict_html({'top1_label': 'Parang', 'top1_score': score, 'verdict': v, 'votes': {'Parang': 7, 'Kawung': 3}}, cal)
    assert f'v-{v}' in out and ui.fmt(score) in out, v

for extreme in (-0.2, 0.0, 0.5, 1.0, 1.3):          # skor di luar skala tidak boleh merusak posisi jarum
    g = ui.gauge_html(extreme, cal)
    assert 'left:' in g and 'NaN' not in g and 'left:nan' not in g.lower()

bad = '<script>alert(1)</script>'
assert '<script>' not in ui.cards_html([{'rank': 1, 'label': bad, 'score': 0.5, 'jpg': None}])
assert '<script>' not in ui.votes_html({bad: 3})
assert '<script>' not in ui.hero_html([bad])
faces = [(c, None) for c in classes]
h = ui.hero_html(classes, faces)
assert h.count('class="sisi"') == 5 and 'translateZ' in h
assert 'prisma' not in ui.hero_html(classes, faces[:2])          # kurang dari 3 sisi: tanpa prisma, tidak galat
assert 'prisma' not in ui.hero_html(classes)                      # tanpa gambar: tidak galat
assert not any(c in (ui.CSS + ''.join(ui.MOTIF_COLORS.values())).lower() for c in ('#0e1630', '#16213f', '#6fa3d6'))  # tanpa biru lama
assert 'gambar tidak tersedia' in ui.cards_html([{'rank': 1, 'label': 'Parang', 'score': 0.5, 'jpg': None}])
assert ui.motif_cards_html(classes, {}) == '<div class="motif-grid"></div>'          # info kosong tidak galat
assert ui.votes_html({})                                                              # tanpa suara tidak galat
for name in classes:                                                                  # catatan harus bahasa untuk pengunjung
    c = info[name]['catatan'].lower()
    assert 'tampilkan' not in c and 'yang saya' not in c, name
rw = [{'rank': i, 'label': 'Parang', 'score': 0.8, 'jpg': None} for i in (1, 2, 3)]
assert 'grid hd' in ui.cards_html(rw, hd=True) and 'grid hd' not in ui.cards_html(rw)
assert ui.cards_html(rw).count('kartu juara') == 1 and ui.cards_html([]) == '<div class="grid"></div>'
print('UJI TAMPILAN LOLOS')
