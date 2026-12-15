"""Uji lingkungan: memastikan paket terpasang dan MobileNetV2 dapat dibuat.

Tidak mengunduh data dan tidak memakai internet (weights=None).
Hasil ditulis ke /results/environment_check.txt.
"""
import os
import platform
import sys

import numpy as np
import pandas as pd
import PIL
import scipy
import skimage
import tensorflow as tf
from skimage.feature import local_binary_pattern

lines = [
    f"python      {sys.version.split()[0]}",
    f"platform    {platform.platform()}",
    f"numpy       {np.__version__}",
    f"pandas      {pd.__version__}",
    f"pillow      {PIL.__version__}",
    f"scipy       {scipy.__version__}",
    f"scikit-image {skimage.__version__}",
    f"tensorflow  {tf.__version__}",
]

# Uji LBP pada citra acak berukuran 224x224
rng = np.random.default_rng(42)
img = rng.integers(0, 256, size=(224, 224), dtype=np.uint8)
lbp = local_binary_pattern(img, P=8, R=1, method="uniform")
lines.append(f"LBP uji     OK, bentuk {lbp.shape}, nilai maks {int(lbp.max())}")

# Uji MobileNetV2 tanpa weights (tanpa internet)
model = tf.keras.applications.MobileNetV2(
    weights=None, include_top=False, pooling="avg", input_shape=(224, 224, 3)
)
x = rng.random((1, 224, 224, 3), dtype=np.float32)
feat = model.predict(x, verbose=0)
lines.append(f"MobileNetV2 OK, dimensi fitur {feat.shape[1]}")
assert feat.shape[1] == 1280, "Dimensi fitur harus 1280"

out_dir = "/results" if os.path.isdir("/results") else "."
with open(os.path.join(out_dir, "environment_check.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
print("LINGKUNGAN OK")
