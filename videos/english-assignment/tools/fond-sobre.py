#!/usr/bin/env python3
"""Remplace l'arrière-plan de assets/montage.mp4 par un fond sobre (Robust Video Matting, ONNX).
Usage : fond-sobre.py modele.onnx entree.mp4 sortie.mp4 [duree_test]"""
import subprocess, sys, time
import numpy as np, onnxruntime as ort

mdl, src, dst = sys.argv[1:4]
duree = sys.argv[4] if len(sys.argv) > 4 else None
W, H = 1080, 1920
so = ort.SessionOptions(); so.intra_op_num_threads = 4
s = ort.InferenceSession(mdl, so, providers=["CPUExecutionProvider"])

# fond sobre : dégradé bleu nuit, halo doux derrière la tête, vignette
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
haut, bas = np.array([38, 50, 72], np.float32), np.array([12, 16, 26], np.float32)
g = (y / H)[..., None]
fond = haut * (1 - g) + bas * g
halo = np.exp(-(((x - W * 0.5) / (W * 0.55)) ** 2 + ((y - H * 0.38) / (H * 0.32)) ** 2))[..., None]
fond = fond + halo * np.array([30, 40, 58], np.float32)
vig = 1 - 0.35 * np.clip(((x - W / 2) / (W * 0.7)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2, 0, 1)[..., None]
fond = np.clip(fond * vig, 0, 255) / 255.0

lim = ["-t", duree] if duree else []
rd = subprocess.Popen(["ffmpeg", "-v", "error", *lim, "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                       *lim, "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                       "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", dst], stdin=subprocess.PIPE)
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
ds = np.array([0.25], np.float32)
n, t0 = 0, time.time()
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
    inp = img.transpose(2, 0, 1)[None]
    fgr, pha, *rec = s.run(None, {"src": inp, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ds})
    a = pha[0, 0][..., None]
    f = fgr[0].transpose(1, 2, 0)
    out = f * a + fond * (1 - a)
    wr.stdin.write((np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes())
    n += 1
    if n % 300 == 0:
        print(n, "images", round(n / (time.time() - t0), 1), "i/s", flush=True)
wr.stdin.close(); wr.wait()
print("fini", n, "images en", round(time.time() - t0), "s")
