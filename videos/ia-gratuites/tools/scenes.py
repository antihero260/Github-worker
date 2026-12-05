# « Des alternatives gratuites à tes abonnements IA » (38 s de voix + carte de fin), style Motion bleu.


def outil(cid, nom, x, y, parent, paye=True, logo=None):
    ico = f'<img src="assets/img/{logo}" alt="" />' if logo else f'<i>{nom[0]}</i>'
    badge = '<span class="prix">€ / mois</span>' if paye else '<span class="gratuit">GRATUIT</span>'
    parent.append(f'<div class="carte claire outil-ia" id="{cid}" style="left: {x}px; top: {y}px; opacity: 0">{ico}<b>{nom}</b>{badge}<em class="barre-o"></em></div>')
    return cid


def barre_outil(cid, t):
    j(f'tl.fromTo("#{cid} .barre-o", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.25, ease: "power2.inOut", immediateRender: false }}, {r(t)});')
    j(f'tl.to("#{cid}", {{ opacity: 0.45, scale: 0.92, duration: 0.25 }}, {r(t + 0.1)});')
    son(t, "clic", 0.28)


# ---------- S1 (0 → 9,3) : sombre — tu dépenses peut-être pour rien ; ChatGPT, Claude, ElevenLabs, Meshy
S = []
scene("sc1", 0, 9.6)
L1 = ligne("Tu dépenses peut-être", 0, 170, 76, align="center", w=1920, parent=S)
L2 = ligne("de l'argent inutilement ?", 0, 260, 110, align="center", w=1920, cle=True, parent=S)
dits(L1, [6, 7, 8]); dits(L2, [10, 12, 13], son_cle="impact-basse")
for k in range(14):
    pid = nid("pc")
    S.append(f'<div class="piece" id="{pid}" data-layout-ignore style="left: {200 + (k * 131) % 1500}px; top: -120px">€</div>')
    j(f'tl.fromTo("#{pid}", {{ y: 0, rotation: 0, opacity: 1 }}, {{ y: {1250 + (k % 3) * 60}, rotation: {(-1) ** k * 220}, duration: {1.6 + (k % 4) * 0.25}, ease: "power2.in", immediateRender: false }}, {r(W(12) + 0.12 * k)});')
son(W(12), "pieces-tintent" if False else "swoosh-vol", 0.24)
PAYES = [("ChatGPT", 22, "logo-openai.svg"), ("Claude", 23, "logo-claude.svg"), ("ElevenLabs", 24, "logo-elevenlabs.svg"), ("Meshy", 25, None)]
for k, (nom, i, logo) in enumerate(PAYES):
    cid = outil(nid("ou"), nom, 150 + k * 420, 560, S, paye=True, logo=logo)
    entre_carte(cid, W(i) - 0.2, "bas")
L3 = ligne("Ces outils sont excellents.", 0, 880, 60, align="center", w=1920, parent=S)
dits(L3, [26, 27, 28, 29])
H.append('<div class="scene" id="sc1">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 9.3, "bleu")

# ---------- S2 (9,3 → 16,0) : bleu — des alternatives gratuites
S = []
scene("sc2", 9.6, 16.9)
L4 = ligne("Mais il existe des", 0, 200, 76, align="center", w=1920, parent=S)
L5 = ligne("alternatives gratuites.", 0, 290, 150, align="center", w=1920, cle=True, parent=S)
dits(L4, [30, 34, 35, 36]); dits(L5, [37, 38], son_cle="impact-basse")
S.append('<div class="cadeau" id="cad2"><i></i><b>GRATUIT</b></div>')
j(f'tl.fromTo("#cad2", {{ opacity: 0, scale: 0.3, rotation: -25 }}, {{ opacity: 1, scale: 1, rotation: -6, duration: 0.6, ease: "back.out(1.8)", immediateRender: false }}, {r(W(38) + 0.2)});')
son(W(38) + 0.2, "power-up", 0.22)
for k in range(10):
    oid = orbe(300 + (k * 173) % 1350, 640 + (k * 97) % 300, 40 + (k % 3) * 25, S, teinte="clair")
    pop("#" + oid, W(39) + 0.08 * k, None)
    derive("#" + oid, W(39) + 0.08 * k + 0.4, 16.9, amp=20, per=3.2)
L6 = ligne("une grande partie du même travail", 0, 920, 56, align="center", w=1920, parent=S)
dits(L6, [42, 43, 44, 45, 46, 47])
H.append('<div class="scene" id="sc2">' + "".join(S) + "</div>")
raccord_flou(16.6, "sombre")


def duel(sid, t0, t1, titre_idx, titre, payes, gratuits, fond_suiv, raccord):
    """Une catégorie : à gauche l'outil payant qui se barre, à droite les alternatives gratuites qui arrivent sur leur nom."""
    S = []
    scene(sid, t0, t1)
    Lt = ligne(titre, 150, 130, 90, parent=S, cle=True)
    dits(Lt, titre_idx, son_cle="impact-basse")
    if not payes:
        gratuits_x = [560 + k * 430 for k in range(len(gratuits))]
    for k, (nom, i, logo) in enumerate(payes):
        cid = outil(nid("ou"), nom, 150, 380 + k * 230, S, paye=True, logo=logo)
        entre_carte(cid, W(i) - 0.25, "gauche")
        barre_outil(cid, W(gratuits[0][1]) - 0.3)
    if payes:
        S.append(f'<div class="fleche-tuto" id="fl{sid}" style="left: 760px; top: {420 + 115 * (len(payes) - 1)}px">➜</div>')
        pop(f"#fl{sid}", W(gratuits[0][1]) - 0.4, "swoosh-court", 0.2)
    for k, (nom, i) in enumerate(gratuits):
        x, y = (1000 + (k % 2) * 430, 330 + (k // 2) * 230 + (k % 2) * 60) if payes else (gratuits_x[k], 470 + (k % 2) * 80)
        cid = outil(nid("ou"), nom, x, y, S, paye=False)
        j(f'tl.fromTo("#{cid}", {{ opacity: 0, scale: 0.5, y: 60 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "back.out(1.7)", immediateRender: false }}, {r(W(i) - 0.15)});')
        son(W(i) - 0.15, "pop-bulle", 0.26)
        derive("#" + cid, W(i) + 0.4, t1, amp=12, per=3.6)
    punch(W(gratuits[0][1]), 1300, 520, 1.05, d=1.2)
    H.append(f'<div class="scene" id="{sid}">' + "".join(S) + "</div>")
    raccord(t1 - 0.3, fond_suiv)


duel("sc3", 16.9, 23.9, [52], "Texte", [("ChatGPT", 53, "logo-openai.svg"), ("Claude", 55, "logo-claude.svg")],
     [("DeepSeek", 59), ("Qwen", 60), ("Mistral Le Chat", 62)], "bleu", lambda t, f: raccord_rideau("#2645B6", t, f))
duel("sc4", 23.9, 29.9, [69], "Voix", [("ElevenLabs", 73, "logo-elevenlabs.svg")], [("TTSMaker", 77), ("Kokoro", 79)], "sombre", lambda t, f: raccord_flou(t, f))
duel("sc5", 29.9, 35.9, [85], "3D", [("Meshy AI", 87, None)], [("Tripo AI", 93), ("Hunyuan3D", 96)], "bleu", lambda t, f: raccord_rideau("#2645B6", t, f))
duel("sc6", 35.9, 40.3, [100], "Images", [], [("FLUX", 104), ("Leonardo AI", 106)], "sombre", lambda t, f: raccord_flou(t, f))
duel("sc7", 40.3, 46.4, [113], "Musique", [], [("MusicGen", 121), ("Stable Audio", 123)], "clair", lambda t, f: raccord_rideau("#F1F3F8", t, f))

# ---------- S8 (46,4 → 60,8) : clair — ce n'est pas tout : les modèles locaux
S = []
scene("sc8", 46.4, 60.8)
L7 = ligne("Mais attends,", 150, 140, 70, couleur="#0F1A4F", parent=S)
L8 = ligne("ce n'est pas tout !", 150, 230, 110, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S)
dits(L7, [125, 126]); dits(L8, [127, 129, 130, 131], son_cle="impact-basse")
S.append('<div class="portable" id="pc8"><div class="ecran"><div class="dl" id="dl8">⬇</div><div class="p-jauge2"><i id="pj8"></i></div><b id="pn8">IA locale</b></div><div class="socle"></div></div>')
entre_carte("pc8", W(137) - 0.3, "droite")
j(f'tl.fromTo("#dl8", {{ y: -60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, repeat: 3, ease: "power2.in", immediateRender: false }}, {r(W(157) - 0.3)});')
j(f'tl.fromTo("#pj8", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 2.4, ease: "power1.inOut", immediateRender: false }}, {r(W(157))});')
son(W(157), "swoosh-vol", 0.2)
son(W(164), "power-up", 0.22)
L9 = ligne("sur ton ordinateur", 150, 470, 64, couleur="#0F1A4F", parent=S)
dits(L9, [141, 142, 143])
c8 = puce("abonnement mensuel", 150, 570, sombre=False, parent=S)
montre_puce(c8, W(145) - 0.1)
barre_puce(c8, W(146) + 0.2)
L10 = ligne("Des modèles locaux.", 150, 720, 100, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S)
dits(L10, [153, 154, 155], son_cle="impact-basse")
punch(W(164), 1400, 520, 1.05, d=1.2)
H.append('<div class="scene" id="sc8">' + "".join(S) + "</div>")
raccord_rideau("#0B0F24", 60.5, "sombre")

# ---------- S9 (60,8 → 66,9) : sombre — les limites des versions gratuites
S = []
scene("sc9", 60.8, 66.9)
L11 = ligne("Bien sûr,", 150, 200, 70, parent=S)
L12 = ligne("parfois des limites.", 150, 290, 110, cle=True, parent=S)
dits(L11, [169, 170]); dits(L12, [175, 176, 177], son_cle="impact-basse")
S.append('<div class="balance" id="bal9"><div class="fleau" id="fl9"><div class="plateau g">Gratuit</div><div class="plateau p">Payant</div></div><div class="pied"></div></div>')
apparait("#bal9", W(171) - 0.2, dy=50)
j(f'tl.to("#fl9", {{ rotation: -8, duration: 0.8, ease: "back.out(2)" }}, {r(W(180))});')
son(W(180), "balaie-petit", 0.2)
c9 = puce("résultats pas toujours identiques", 150, 560, parent=S)
montre_puce(c9, W(180))
H.append('<div class="scene" id="sc9">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 66.6, "bleu")

# ---------- S10 (66,9 → 72,4) : bleu — pourquoi payer systématiquement ?
S = []
scene("sc10", 66.9, 72.4)
L13 = ligne("Pourquoi payer", 0, 230, 90, align="center", w=1920, parent=S)
L14 = ligne("systématiquement ?", 0, 340, 150, align="center", w=1920, cle=True, parent=S)
dits(L13, [190, 191]); dits(L14, [192], son_cle="impact-basse")
for k in range(10):
    pid = nid("pc")
    S.append(f'<div class="piece" id="{pid}" data-layout-ignore style="left: {300 + (k * 137) % 1300}px; top: 1150px">€</div>')
    j(f'tl.fromTo("#{pid}", {{ y: 0, opacity: 1 }}, {{ y: -{700 + (k % 3) * 80}, rotation: {(-1) ** k * 180}, duration: 1.2, ease: "power2.out", immediateRender: false }}, {r(W(195) + 0.08 * k)});')
son(W(195), "bonne-reponse", 0.22)
L15 = ligne("quand le gratuit fait déjà le travail.", 0, 640, 60, align="center", w=1920, parent=S)
dits(L15, [193, 195, 196, 199, 199, 200, 201])
H.append('<div class="scene" id="sc10">' + "".join(S) + "</div>")
raccord_flou(72.2, "sombre")

# ---------- S11 (72,4 → 77,4) : abonne-toi
S = []
scene("sc11", 72.4, DUREE)
L16 = ligne("Abonne-toi !", 0, 260, 160, align="center", w=1920, cle=True, parent=S)
dits(L16, [203], son_cle="impact-basse")
S.append('<div class="abonne" id="ab11" style="top: 560px"><span>S\'abonner</span><i class="cloche" id="cl11">🔔</i></div>')
pop("#ab11", W(205), "pop-sec", 0.22)
j(f'tl.to("#cl11", {{ rotation: 18, duration: 0.12, yoyo: true, repeat: 7, ease: "sine.inOut" }}, {r(W(206))});')
son(W(206), "notif-positive", 0.22)
L17 = ligne("d'autres technologies que tu ne connais pas", 0, 820, 52, align="center", w=1920, parent=S)
dits(L17, [208, 209, 210, 211, 212, 213, 215])
for k, (x, y, d) in enumerate([(180, 160, 110), (1650, 230, 90), (1520, 760, 120), (280, 760, 80)]):
    oid = orbe(x, y, d, S, teinte="clair")
    pop("#" + oid, 72.6 + 0.2 * k, None)
    derive("#" + oid, 73.0 + 0.2 * k, DUREE, amp=22, per=3.6)
H.append('<div class="scene" id="sc11">' + "".join(S) + "</div>")
