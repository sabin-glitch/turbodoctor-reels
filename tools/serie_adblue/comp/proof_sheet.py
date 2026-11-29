# Contact sheet: one frame from the middle of every row.   FILM=3 python3 proof_sheet.py -> proof/sheet_3.jpg
import os, cv2, numpy as np
import film as F
ims = []
for i in range(len(F.T0)):
    t = (F.T0[i] + F.T1[i]) / 2
    try: arr = cv2.cvtColor(F.frame(t).toarray(), cv2.COLOR_RGBA2BGR)
    except Exception as e: arr = np.zeros((1920, 1080, 3), np.uint8); cv2.putText(arr, 'LIPSA ' + str(e)[:30], (40, 900), 0, 2, (0, 0, 255), 4)
    im = cv2.resize(arr, (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(im, str(i), (8, 470), 0, 0.9, (0, 255, 255), 2); ims.append(im)
while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
g = np.vstack([np.hstack(ims[r:r + 8]) for r in range(0, len(ims), 8)])
os.makedirs('proof', exist_ok=True); cv2.imwrite(f'proof/sheet_{F.FILM}.jpg', g, [cv2.IMWRITE_JPEG_QUALITY, 80]); print('sheet', F.FILM, len(F.T0))
