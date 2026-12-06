# planșă cu cadre alese: python3 fr.py out.jpg film:rând:u film:rând:u ...
import sys, cv2, numpy as np, pk
ims = []; cache = {}
for a in sys.argv[2:]:
    f, r, u = a.split(':'); F = cache.setdefault(f, pk.Film(f)); buf, s = pk.new_surface(); r = int(r); u = float(u)
    F.frame(s.getCanvas(), F.t0[r - 1] + u * (F.t0[r] - F.t0[r - 1])); ims.append(cv2.resize(cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR), (405, 720), interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1], np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 85])
