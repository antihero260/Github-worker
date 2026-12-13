"""Sous-titres de la nouvelle prise : mots de whisper corrigés (orthographe), temps ramenés au montage sans silences."""
import json
W = json.load(open("work/v2/mots.json"))[:269]
C = {4: "", 6: "Josias", 7: "Koffi.", 11: "Master's", 26: "Importance", 32: "career.", 86: "Best", 87: "or/and", 88: "", 89: "worst",
     94: "holidays?", 102: "Grand-Bassam", 103: "", 110: "the", 114: "grilled", 115: "fish,", 137: "got", 138: "sick",
     145: "flu,", 163: "it", 164: "taught", 165: "me to", 175: "mistakes", 192: "mistake", 194: "always", 195: "translate", 196: "French",
     206: "was", 219: "Now,", 233: "videos", 235: "podcasts.", 240: "subtitles.", 241: "", 242: "Repeat", 245: "loud,",
     255: "Conclusion:", 257: "conclude,", 261: "key", 268: "watching!"}
S = json.load(open("work/v2/segments.json"))
def tm(t):
    acc = 0.0
    for a, b in S:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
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
