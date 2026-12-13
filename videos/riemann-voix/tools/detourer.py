#!/usr/bin/env python3
"""Détourage propre des portraits gravés (retour du 5 déc. 2026 : « Riemann mal découpé »).
Masque de hyperframes remove-background, puis : trous bouchés (chemise blanche), contour resserré et adouci (plus de halo
de papier), petits îlots supprimés, bas du buste en fondu. Usage : python3 tools/detourer.py nom brut.png [erosion]"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
nom, brut = sys.argv[1], sys.argv[2]
ero = int(sys.argv[3]) if len(sys.argv) > 3 else 7
src = Image.open(ICI / f"assets/img/{nom}.jpg").convert("RGB")
a = np.asarray(Image.open(brut).convert("RGBA"))[:, :, 3] > 110
a = nd.binary_closing(a, iterations=6)
a = nd.binary_fill_holes(a)
a = nd.binary_erosion(a, iterations=ero)
lab, n = nd.label(a)
a = lab == (1 + int(np.argmax(nd.sum(a, lab, range(1, n + 1)))))
A = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(float) / 255
y = np.arange(A.shape[0])[:, None] / A.shape[0]
A *= np.clip((0.97 - y) / 0.17, 0, 1)
rgb = np.asarray(src).astype(float)
L = rgb.mean(2) / 255
bord = (A < 0.98) & (A > 0)
A = np.where(bord, A * np.clip((1.02 - L) / 0.25, 0.25, 1), A)
im = Image.fromarray(np.dstack([rgb, A * 255]).astype(np.uint8), "RGBA")
im = im.crop(im.getbbox())
if im.height > 1000:
    im = im.resize((round(im.width * 1000 / im.height), 1000), Image.LANCZOS)
im.save(ICI / f"assets/decoupes/{nom}.png", optimize=True)
print(nom, im.size)
