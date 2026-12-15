"""Ekstraksi fitur dan pencarian untuk aplikasi web.

Fungsi di sini adalah salinan logika yang dipakai pada eksperimen (notebook Bagian A):
LBP multiskala uniform (8,1), (16,2), (24,3) = 54 dimensi, MobileNetV2 beku (ImageNet, avg pooling) = 1280 dimensi,
keduanya dinormalisasi L2, lalu fusi skor kosinus: skor = alpha * skor_MobileNetV2 + (1 - alpha) * skor_LBP.
"""
import numpy as np
from PIL import Image, ImageOps

INPUT_SIZE = (224, 224)
LBP_SCALES = ((8, 1), (16, 2), (24, 3))
EPS = 1e-12


def l2_normalize(array):
    array = np.asarray(array, dtype=np.float32)
    return array / np.maximum(np.linalg.norm(array, axis=-1, keepdims=True), EPS)


def to_rgb224(image):
    """Praproses citra kueri asli (S0): putar sesuai EXIF, RGB, ubah ukuran bilinear 224x224, uint8."""
    image = ImageOps.exif_transpose(image).convert('RGB')
    image = image.resize(INPUT_SIZE, Image.Resampling.BILINEAR)
    return np.asarray(image, dtype=np.uint8)


def lbp_feature(rgb):
    from skimage.feature import local_binary_pattern
    gray = np.asarray(Image.fromarray(np.asarray(rgb, dtype=np.uint8)).convert('L'), dtype=np.uint8)
    parts = []
    for points, radius in LBP_SCALES:
        values = local_binary_pattern(gray, points, radius, method='uniform')
        border = int(np.ceil(radius))
        values = values[border:-border, border:-border]
        histogram = np.bincount(values.astype(np.int32).ravel(), minlength=points + 2).astype(np.float32)
        assert len(histogram) == points + 2
        parts.append(histogram / max(float(histogram.sum()), 1.0))
    feature = l2_normalize(np.concatenate(parts))
    assert feature.shape == (54,) and np.isfinite(feature).all()
    return feature


def load_mobilenet():
    """Memuat MobileNetV2 beku. Bobot ImageNet diunduh otomatis saat pertama kali."""
    import tensorflow as tf
    model = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3), alpha=1.0, include_top=False,
                                              weights='imagenet', pooling='avg')
    model.trainable = False

    @tf.function(input_signature=[tf.TensorSpec([None, 224, 224, 3], tf.float32)])
    def infer(batch):
        return model(tf.keras.applications.mobilenet_v2.preprocess_input(batch), training=False)

    infer(tf.zeros([1, 224, 224, 3], tf.float32)).numpy()

    def extract(rgb_batch):
        return l2_normalize(infer(tf.convert_to_tensor(np.asarray(rgb_batch, dtype=np.float32))).numpy())

    return extract


def query_features(image, extract):
    """Fitur satu citra kueri (objek PIL). Mengembalikan (mobilenet 1280-D, lbp 54-D)."""
    rgb = to_rgb224(image)
    return extract(rgb[None])[0], lbp_feature(rgb)


def search(feat_mobile, feat_lbp, gallery_mobile, gallery_lbp, alpha=0.8, top_k=10):
    """Peringkat galeri untuk tiga model. Mengembalikan dict model -> (indeks, skor) berurutan menurun.
    Urutan seri mengikuti indeks galeri (sort stabil), sama seperti pada eksperimen."""
    s_m = gallery_mobile @ feat_mobile
    s_l = gallery_lbp @ feat_lbp
    scores = {'MobileNetV2': s_m, 'LBP': s_l, 'Fusi': alpha * s_m + (1.0 - alpha) * s_l}
    out = {}
    for name, s in scores.items():
        order = np.argsort(-s, kind='stable')[:top_k]
        out[name] = (order, s[order])
    return out
