"""Part B shot table (absolute reel times). Photo shots: view A -> view B (Ken Burns), cut on word boundaries."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pb_lib import View
T0, SEND = 27.1, 131.0
Z1, Z2 = 'z1/20251110_', 'z2/IMG_20260219_'
P = {  # photo: (path, rotate degrees, pad l t r b)
 'nov':   (Z1 + '151953.jpg', 0, (0, 0, 0, 0)),
 'ext':   (Z2 + '124623_795.jpg', 0, (0, 60, 0, 0)),
 'inlet': (Z2 + '124614_136.jpg', 0, (0, 0, 0, 320)),
 'wheel': (Z2 + '124655_585.jpg', 180, (0, 460, 120, 0)),
 'core':  (Z2 + '125103_775.jpg', 0, (0, 0, 0, 700)),
 'mic1':  (Z2 + '131218_727.jpg', 0, (0, 0, 0, 0)),
 'mic2':  (Z2 + '131223_946.jpg', 0, (0, 0, 0, 0)),
 'house': (Z2 + '125046_701.jpg', 0, (0, 0, 0, 0)),
 'ext2':  (Z2 + '124620_939.jpg', 0, (0, 0, 0, 0)),
}
SH = [  # id, t0, t1, kind, photo, view A, view B, ease
 ('s1',   27.10, 32.30, 'photo', 'nov',   View((1250, 1850), (540, 900), 0.478), View((1300, 1800), (540, 880), 0.56), 'soft'),
 ('s2',   32.30, 35.25, 'photo', 'ext',   View((1900, 1500), (540, 760), 0.50), View((1900, 1450), (540, 760), 0.55), 'soft'),
 ('s3',   35.25, 39.45, 'photo', 'inlet', View((1959, 2538), (540, 900), 0.375), View((1937, 2538), (540, 860), 0.80), 'io'),
 ('s4',   39.45, 44.00, 'photo', 'wheel', View((2460, 1825), (540, 850), 0.38), View((2460, 1825), (540, 850), 0.41), 'soft'),
 ('s5',   44.00, 50.80, 'photo', 'core',  View((2170, 2800), (540, 880), 0.36), View((2170, 2760), (540, 880), 0.40), 'soft'),
 ('s6a',  50.80, 55.05, 'photo', 'mic1',  View((1500, 1750), (540, 860), 0.80), View((3500, 2100), (540, 860), 0.80), 'soft'),
 ('s6b',  55.05, 58.15, 'photo', 'mic2',  View((3000, 2100), (540, 900), 0.52), View((3050, 2350), (540, 900), 0.62), 'soft'),
 ('s7',   58.15, 63.25, 'photo', 'house', View((1700, 2500), (540, 860), 0.40), View((1700, 2450), (540, 860), 0.45), 'soft'),
 ('s8',   63.25, 70.15, 'engine', None, None, None, None),
 ('s9',   70.15, 72.95, 'wide3d', None, None, None, None),
 ('s10',  72.95, 78.85, 'close3d', 'hit6', None, None, None),
 ('s11a', 78.85, 82.55, 'photo', 'core',  View((1500, 2500), (540, 860), 0.62), View((1650, 2450), (540, 860), 0.70), 'soft'),
 ('s11b', 82.55, 86.85, 'photo', 'wheel', View((2100, 1500), (540, 860), 0.62), View((2250, 1650), (540, 860), 0.56), 'soft'),
 ('s12',  86.85, 93.00, 'close3d', 'berry', None, None, None),
 ('s13a', 93.00, 96.05, 'close3d', 'berryhit', None, None, None),
 ('s13b', 96.05, 99.95, 'close3d', 'fast', None, None, None),
 ('s14',  99.95, 107.00, 'photo', 'inlet', View((1959, 2538), (540, 880), 0.56), View((1959, 2538), (540, 900), 0.42), 'soft'),
 ('s15',  107.00, 114.42, 'photo', 'core', View((2000, 2800), (540, 1000), 0.40), View((2000, 2800), (540, 1000), 0.44), 'soft'),
 ('s16',  114.42, 117.85, 'photo', 'wheel', View((2460, 1825), (540, 850), 0.40), View((2460, 1825), (540, 850), 0.46), 'soft'),
 ('s17a', 117.85, 122.50, 'photo', 'ext2', View((1500, 1700), (540, 800), 0.42), View((1500, 1900), (540, 800), 0.46), 'soft'),
 ('s17b', 122.50, 131.00, 'still3d', None, None, None, None),
]

PTS = {  # annotation points in photo pixels (after rotation), followed through the Ken Burns move
 's1':   dict(edge=(1815, 2360), oil=(1815, 1590)),
 's3':   dict(wheel=(1937, 2538)),
 's4':   dict(e1=(2260, 1078), e2=(3018, 1309), e3=(3186, 2078), e4=(2592, 2601), e5=(1847, 2430), e6=(1692, 1628), c=(2460, 1825)),
 's5':   dict(nut=(1689, 2217), blade=(2651, 3475)),
 's7':   dict(wall1=(1510, 2420), wall2=(2600, 3070)),
 's11a': dict(a=(1225, 2305), b=(1855, 1890), f=(1164, 3055)),
 's15':  dict(a=(1225, 2305), b=(1855, 1890), e=(1824, 3294), f=(1164, 3055)),
 's16':  dict(e1=(2260, 1078), e2=(3018, 1309), e3=(3186, 2078), e4=(2592, 2601), e5=(1847, 2430), e6=(1692, 1628)),
}
HOLD = {'s3': 0.60}          # the move ends at this fraction of the shot, then holds
DIM = {'s15': 0.50}          # background darkened under a card
UNDIM = {'s15': (140, 153)}   # s15: sharp and bright again when the voice says „Și nimeni nu acceptă o roată lovită” (112,0 s)
