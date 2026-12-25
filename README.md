# Pencari Motif Batik (LBP + MobileNetV2 + fusi skor)

Aplikasi Streamlit untuk mencari citra batik paling mirip dari galeri lima motif
(Kawung, Megamendung, Parang, Sekarjagad, Truntum) dan memberi peringatan "tidak yakin"
bila foto kemungkinan bukan salah satu motif tersebut.

Penulis: Kelvin Pratama (202310370311382) dan Erwin Dinata (202310370311370), Informatika UMM.
Pembimbing: Dr. Ir. Agus Eko Minarno.

## Menjalankan
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Bobot ImageNet MobileNetV2 diunduh otomatis pada pencarian pertama.

## Isi
- `streamlit_app.py` antarmuka; `retrieval.py` logika pencarian dan keyakinan; `batik_features.py` ekstraksi fitur (identik dengan eksperimen, diuji kesetaraannya dengan kosinus 1,0).
- `data/` fitur galeri (2.358 citra unik), label, konfigurasi, kartu motif bersumber (`motif_info.json`), hasil kalibrasi (`calibration.json`).
- `data/thumbs.zip` gambar mini 128 px (cadangan); `thumbs_hd_*.zip` gambar mini 224 px. `ui.py` tampilan, `fonts/` font Fraunces dan Figtree (lisensi OFL). `results/` ringkasan hasil penelitian (CSV).
- `calibrate.py` menghitung ambang "tidak yakin" (leave-one-class-out) dari fitur galeri. `test_logic.py` menguji pencarian.
- `run` dan `check_environment.py` untuk Code Ocean (Reproducible Run).

## Batasan
Hanya lima motif. Skor kemiripan bukan probabilitas. Label dataset belum ditinjau ahli batik.
Ambang dikalibrasi pada citra dataset, bukan pada foto kamera. Lihat tab "Tentang dan batasan" di aplikasi.

## Data dan lisensi
Galeri (fitur dan gambar mini) berasal dari dataset "Batik Kawung, Megamendung, Parang, Sekarjagad, and Truntum Image Dataset"
oleh Muhammad Taufik Dwi Putra dan M Fauzan Al Zamzami, Mendeley Data, DOI 10.17632/5hp2dg7n3m.1, lisensi CC BY 4.0.
Gambar mini telah diperkecil (maks. 128 piksel). Atribusi wajib dipertahankan.
