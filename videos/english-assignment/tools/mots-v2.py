"""Sous-titres de la nouvelle prise : mots de whisper corrigés (orthographe), temps ramenés au montage sans silences."""
import json
W = json.load(open("work/v2/mots.json"))[:269]
C = {4: "Attuoman", 6: "Josias", 7: "Koffi.", 11: "Master's", 26: "Importance", 32: "career.", 86: "Best", 87: "or/and", 88: "", 89: "worst",
     94: "holidays?", 102: "Grand-Bassam", 103: "", 110: "the", 114: "grilled", 115: "fish,", 137: "got", 138: "sick",
     144: "", 145: "palu,", 163: "it", 164: "taught", 165: "me to", 175: "mistakes", 192: "mistake", 194: "always", 195: "translate", 196: "French",
     206: "was", 219: "Now,", 233: "videos", 235: "podcasts.", 240: "subtitles.", 241: "", 242: "Repeat", 245: "loud,",
     255: "Conclusion:", 257: "conclude,", 261: "key", 268: "watching!"}
FIX = {51: (41.7, 42.4), 52: (42.5, 42.9), 53: (43.0, 43.7), 54: (43.8, 44.0), 55: (44.1, 44.4), 56: (44.5, 45.1), 57: (45.2, 45.6),
       58: (45.7, 46.1), 59: (49.6, 50.1), 60: (50.2, 50.45), 170: (116.28, 116.7), 219: (159.2, 159.5), 220: (161.5, 161.75),
       221: (161.8, 162.05), 222: (162.1, 162.35), 242: (179.3, 179.58), 243: (179.6, 179.98), 244: (180.0, 180.18), 245: (180.2, 180.88)}
C[170] = "health."
for i, (x, y) in FIX.items():
    W[i][0], W[i][1] = x, y
S = json.load(open("work/v2/segments.json"))
DV = json.load(open("work/v2/durees-video.json"))  # durée réelle (images) de chaque morceau
def tm(t):
    acc = 0.0
    for (a, b), dv in zip(S, DV):
        if t < a: return acc
        if t <= b: return acc + min(t - a, dv)
        acc += dv
    return acc
M = []
for i, (a, b, w, p) in enumerate(W):
    txt = C.get(i, w.strip())
    if not txt: continue
    M.append([round(tm(a), 3), round(max(tm(b), tm(a) + 0.05), 3), txt, i])
json.dump(M, open("work/v2/mots-montage.json", "w"), ensure_ascii=False)
print(len(M), M[-1])
for k, m in enumerate(M):
    if m[2].startswith(("Question", "Conclusion")): print(k, m)
