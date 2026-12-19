#!/usr/bin/env python3
import numpy as np
from PIL import Image

RES = 0.05
OX, OY = -7.0, -6.5
W, H = int(14/RES), int(13/RES)
img = np.full((H, W), 254, dtype=np.uint8)

def rect(cx, cy, sx, sy):
    c0 = int((cx - sx/2 - OX)/RES); r0 = H-1 - int((cy + sy/2 - OY)/RES)
    c1 = int((cx + sx/2 - OX)/RES); r1 = H-1 - int((cy - sy/2 - OY)/RES)
    img[max(r0,0):min(r1+1,H), max(c0,0):min(c1+1,W)] = 0

def disc(cx, cy, rad):
    c, r = int((cx - OX)/RES), H-1 - int((cy - OY)/RES)
    rp = int(rad/RES)
    yy, xx = np.ogrid[:H, :W]
    m = (xx-c)**2 + (yy-r)**2 <= rp**2
    img[m] = 0

# الحيطان
rect(0, 6.5, 14, 0.2); rect(0, -6.5, 14, 0.2)
rect(7, 0, 0.2, 13); rect(-7, 0, 0.2, 13)

# الطاولات + كراسي
for tx, ty in [(-3,3),(-3,-3),(0,3),(0,-3),(3,3),(3,-3)]:
    rect(tx, ty, 0.85, 0.85)
    rect(tx, ty+0.7, 0.42, 0.42); rect(tx, ty-0.7, 0.42, 0.42)

# البار + النباتات
rect(0, -5.5, 1.0, 0.6)
for px, py in [(6,5),(-6,5),(6,-5),(-6,-5)]:
    disc(px, py, 0.4)

Image.fromarray(img).save('/home/khaled/restaurant_map.pgm')
with open('/home/khaled/restaurant_map.yaml','w') as f:
    f.write(f"image: /home/khaled/restaurant_map.pgm\nresolution: {RES}\n")
    f.write(f"origin: [{OX}, {OY}, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n")
print("✅ Map generated!")
