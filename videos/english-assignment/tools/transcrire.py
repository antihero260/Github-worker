import json, sys, wave
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=4)
out = {}
for f in sys.argv[2:]:
    w_ = wave.open(f); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(a, language="en", word_timestamps=True, vad_filter=False, beam_size=5)
    words = []
    for s in segs:
        for w in s.words:
            words.append([round(w.start, 2), round(w.end, 2), w.word, round(w.probability, 2)])
    out[f.split("/")[-1]] = words
    print(f, len(words), flush=True)
json.dump(out, open(sys.argv[-1].replace(".wav","")+"-mots.json" if "montage2" in sys.argv[-1] else "work/mots.json", "w"), ensure_ascii=False, indent=0)
