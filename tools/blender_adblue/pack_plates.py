"""Packs the rendered plates (out/*_*.png, converted to 8 bit) + the anchor files into plates.tar, so the stills, boards and clip can be made again without Blender."""
import os, glob, io, tarfile, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
with tarfile.open(os.path.join(HERE, 'plates.tar'), 'w') as tar:
    for p in sorted(glob.glob(os.path.join(HERE, 'out', '*_*.png'))):
        a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if a.dtype == np.uint16: a = ((a.astype(np.float32) + 128.0) / 257.0).astype(np.uint8)
        ok, buf = cv2.imencode('.png', a, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        ti = tarfile.TarInfo('out/' + os.path.basename(p)); ti.size = len(buf); tar.addfile(ti, io.BytesIO(buf.tobytes()))
    for p in sorted(glob.glob(os.path.join(HERE, 'out', '*_info.json'))):
        tar.add(p, 'out/' + os.path.basename(p))
print('plates.tar', os.path.getsize(os.path.join(HERE, 'plates.tar')) // 2 ** 20, 'MB')
