# planșă din fișierul final: python3 qsheet.py film.mp4 out.jpg t1 t2 ...
import sys, subprocess, cv2, numpy as np
ims = []
for t in sys.argv[3:]:
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', t, '-i', sys.argv[1], '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    a = cv2.imdecode(np.frombuffer(p, np.uint8), cv2.IMREAD_COLOR); a = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA)
    cv2.putText(a, t + 's', (6, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1); ims.append(a)
cols = 8; ims += [np.zeros_like(ims[0])] * ((-len(ims)) % cols)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[k:k + cols]) for k in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 84])
