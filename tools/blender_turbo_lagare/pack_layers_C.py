"""Straturile variantei C (rulmenti): PNG pe 8 biti in layers8C/ si arhiva layers_C.tar (pentru depozit)."""
import os, glob, tarfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'out'); DST = os.path.join(HERE, 'layers8C'); os.makedirs(DST, exist_ok=True)
names = sorted(sum((glob.glob(os.path.join(SRC, g)) for g in ('T?_C.png', 'oilC_*.png', 'trC_*.png', 'cartC_*.png')), []))
for p in names:
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a.dtype == np.uint16: a = ((a.astype(np.float32) + 128.0) / 257.0).astype(np.uint8)
    cv2.imwrite(os.path.join(DST, os.path.basename(p)), a, [cv2.IMWRITE_PNG_COMPRESSION, 9])
open(os.path.join(DST, 'info.json'), 'wb').write(open(os.path.join(SRC, 'info.json'), 'rb').read())
with tarfile.open(os.path.join(HERE, 'layers_C.tar'), 'w') as t:
    for p in sorted(os.listdir(DST)): t.add(os.path.join(DST, p), arcname='out/' + p)
print(len(names), 'straturi ->', round(os.path.getsize(os.path.join(HERE, 'layers_C.tar')) / 1e6, 1), 'MB')
