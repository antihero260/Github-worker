# Tuto « Créer des vidéos pro avec l'IA » : le montage scène par scène, chaque mot affiché tombe sur le mot dit (W(i)).
# Exécuté par construire.py après _tete.py et aides.py.

# ================================================================ S1 (0 → 7,8) : sombre — HOOK : un monde de vidéos que la caméra traverse
S = []
scene("sc1", 0, 7.8)
LOIN, MILIEU, PRES = [], [], []
for k, (x, y, d) in enumerate([(-700, 150, 90), (300, 900, 70), (1500, 80, 60), (2300, 850, 100), (2900, 200, 80), (-1100, 700, 120)]):
    LOIN.append(f'<div class="orbe" data-layout-ignore style="left: {x}px; top: {y}px; width: {d}px; height: {d}px; opacity: 0.55; '
                f'background: radial-gradient(circle at 32% 30%, #FFFFFF 0%, #9DB0FF 18%, #3B5BEA 55%, #12207A 100%)"></div>')
# milieu : un mur de vidéos qui jouent (nos propres vidéos + vraies vidéos de montage)
MUR = [("assets/clips/nous1.mp4", 540, 120, 480), ("assets/clips/nous5.mp4", 1120, 80, 400), ("assets/video/44071.mp4", 1600, 420, 440),
       ("assets/clips/nous3.mp4", 2120, 140, 460), ("assets/clips/nous2.mp4", 2280, 620, 420), ("assets/video/50605.mp4", 120, 660, 400),
       ("assets/clips/nous6.mp4", 1080, 720, 380)]
mur_ids = []
for k, (src, x, y, w) in enumerate(MUR):
    mur_ids.append(video_carte(nid("mv"), src, x, y, w, round(w * 9 / 16), 0, 7.9, MILIEU, depart=0.3 * k, cadre="sombre"))
# zone gauche : le vidéaste détouré et une timeline de logiciel de montage (« sans être monteur »)
vid_c = decoupe("videaste", -760, 300, 520, MILIEU, op=0)
tl_html = ['<div class="timeline-m" id="tlm" style="left: -1180px; top: 760px; opacity: 0">']
for k in range(4):
    for m in range(5):
        tl_html.append(f'<i style="left: {m * 150 + (k * 37) % 60}px; top: {k * 38}px; width: {90 + (k * 53 + m * 31) % 80}px; '
                       f'background: {["#5B78FF", "#9DB0FF", "#3B5BEA", "#7C92FF"][k]}"></i>')
tl_html.append('<b class="tete-lecture" id="tlm-t"></b></div>')
MILIEU.append("".join(tl_html))
# zone droite lointaine : la carte de code (« sans savoir coder »)
MILIEU.append('<div class="carte-code-mini" id="ccm" style="left: 2700px; top: 300px; opacity: 0">'
              '<span>&lt;div class="titre"&gt;</span><span>  tl.from(".titre", { y: 80 })</span><span>&lt;/div&gt;</span></div>')
S.append('<div class="couche" id="c1loin">' + "".join(LOIN) + '</div><div class="couche" id="c1milieu">' + "".join(MILIEU) + '</div>'
         '<div class="couche" id="c1pres"></div>')
for k, vid in enumerate(mur_ids):
    pop("#" + vid, 0.15 + 0.1 * k, "pop-sec" if k % 2 == 0 else None, 0.2)
S.append('<div class="voile-texte" id="voile1"></div>')
j(f'tl.to({["#" + v for v in mur_ids]!r}, {{ opacity: 0.3, filter: "blur(4px)", duration: 0.5 }}, {r(W(16) - 0.4)});')
CAM = [(0.0, 0, 0, 1.0, 0.7), (W(8) - 0.1, 0, 0, 1.12, 1.0), (W(11) - 0.1, 650, 20, 1.0, 1.2), (W(16) - 0.35, -900, 0, 1.0, 1.1),
       (W(21) - 0.3, 1900, -20, 1.05, 1.2), (W(24) - 0.1, 400, 0, 0.82, 0.6)]
j('tl.set(["#c1loin", "#c1milieu", "#c1pres"], { scale: 1.3, transformOrigin: "50% 50%" }, 0);')
monde("sc1", [("c1loin", 0.5), ("c1milieu", 1.0), ("c1pres", 1.25)], CAM)
son(0.0, "trailer-impact", 0.26)
son(0.02, "souffle-cine", 0.3)
L1 = ligne("Créer des vidéos", 0, 330, 80, align="center", w=1920, parent=S)
L2 = ligne("professionnelles", 0, 420, 150, align="center", w=1920, cle=True, parent=S)
dits(L1, [8, 9, 10]); dits(L2, [11], son_cle="impact-basse")
sort([L1[0], L2[0]], W(12) - 0.2)
L3 = ligne("avec une", 0, 330, 80, align="center", w=1920, parent=S)
L4 = ligne("IA", 0, 410, 240, align="center", w=1920, cle=True, parent=S)
dits(L3, [12, 13]); dits(L4, [14], son_cle="impact-basse")
H.append('<div class="flash" id="flash1"></div>')
j(f'tl.fromTo("#flash1", {{ opacity: 0.4 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {r(W(14) - 0.06)});')
sort([L3[0], L4[0]], W(16) - 0.4)
j(f'tl.fromTo("#{vid_c}", {{ opacity: 0, y: 120, filter: "blur(10px) grayscale(1)" }}, {{ opacity: 1, y: 0, filter: "blur(0px) grayscale(1)", duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(W(16) - 0.2)});')
apparait("#tlm", W(17) - 0.2, dy=40)
j(f'tl.fromTo("#tlm-t", {{ x: 0 }}, {{ x: 700, duration: 2.2, ease: "none", immediateRender: false }}, {r(W(17))});')
L5 = ligne("sans être", 1080, 330, 76, parent=S)
c_m = puce("monteur vidéo", 1080, 430, parent=S)
S[-1] = S[-1].replace('class="puce"', 'class="puce grosse-puce"')
dits(L5, [16, 17])
montre_puce(c_m, W(18) - 0.1)
barre_puce(c_m, W(19) + 0.2)
sort([L5[0], c_m], W(21) - 0.4)
apparait("#ccm", W(21) - 0.3, dy=40)
L6 = ligne("sans savoir", 150, 330, 76, parent=S)
c_c = puce("coder", 150, 430, parent=S)
S[-1] = S[-1].replace('class="puce"', 'class="puce grosse-puce"')
dits(L6, [21, 22])
montre_puce(c_c, W(23) - 0.1)
barre_puce(c_c, W(23) + 0.35)
sort([L6[0], c_c], 7.3, d=0.2)
H.append('<div class="scene" id="sc1">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 7.5, "bleu")

# ================================================================ S2 (7,8 → 10,2) : bleu — je vais te montrer comment faire
S = []
scene("sc2", 7.8, 10.2)
L7 = ligne("Je vais te montrer", 0, 260, 76, align="center", w=1920, parent=S)
L8 = ligne("comment faire.", 0, 350, 150, align="center", w=1920, cle=True, parent=S)
dits(L7, [27, 28, 29, 30]); dits(L8, [31, 32], son_cle="impact-basse")
S.append('<div class="bouton-play" id="play2"><i></i></div>')
j(f'tl.fromTo("#play2", {{ opacity: 0, scale: 0.3, rotation: -40 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(1.7)", immediateRender: false }}, {r(W(31))});')
j(f'tl.to("#play2", {{ scale: 1.08, duration: 0.4, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {r(W(32) + 0.4)});')
son(W(31), "power-up", 0.2)
for k in range(3):
    did = nid("pt")
    S.append(f'<div class="pas-pt" id="{did}" style="left: {870 + k * 70}px">{k + 1}</div>')
    pop("#" + did, W(32) + 0.1 * k, "pop-bulle", 0.16)
H.append('<div class="scene" id="sc2">' + "".join(S) + "</div>")
raccord_flou(9.95, "sombre")

# ================================================================ S3 (10,2 → 18,9) : sombre — pas forcément Claude : d'autres IA comme Codex
S = []
scene("sc3", 10.2, 18.9)
L9 = ligne("Pas forcément", 150, 250, 76, parent=S)
L10 = ligne("Claude.", 150, 340, 150, cle=True, parent=S)
dits(L9, [41, 42]); dits(L10, [43], son_cle="impact-basse")
S.append('<div class="carte claire logo-carte" id="lc-claude" style="left: 1080px; top: 230px; opacity: 0"><img src="assets/img/logo-claude.svg" alt="" /><b>Claude</b></div>')
entre_carte("lc-claude", W(43) - 0.3, "droite")
S.append('<div class="carte claire logo-carte" id="lc-codex" style="left: 1440px; top: 470px; opacity: 0"><img src="assets/img/logo-openai.svg" alt="" /><b>Codex</b></div>')
for k, (x, y) in enumerate([(1180, 560), (1620, 230), (1350, 780), (1760, 720)]):
    gid = nid("ia")
    S.append(f'<div class="ia-fantome" id="{gid}" style="left: {x}px; top: {y}px; opacity: 0">&lt;/&gt;</div>')
    pop("#" + gid, W(50) + 0.15 * k, "pop-sec" if k % 2 == 0 else None, 0.16)
    derive("#" + gid, W(50) + 0.15 * k + 0.4, 18.9, amp=16, per=3.4)
L11 = ligne("D'autres IA qui programment,", 150, 590, 60, parent=S)
L12 = ligne("comme Codex.", 150, 680, 110, cle=True, parent=S)
dits(L11, [48, 50, 51, 53]); dits(L12, [54, 55], son_cle="impact-basse")
entre_carte("lc-codex", W(55) - 0.3, "droite")
derive("#lc-claude", W(43) + 0.4, 18.9, amp=12, per=4.0)
H.append('<div class="scene" id="sc3">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 18.6, "clair")

# ================================================================ S4 (18,9 → 25,6) : clair — pourquoi ? tout repose sur du code ; Claude est doué
S = []
scene("sc4", 18.9, 25.6)
L13 = ligne("Pourquoi ?", 0, 120, 120, couleur="#0F1A4F", align="center", w=1920, parent=S)
dits(L13, [60])
CODE = ['<div class="titre">', '  Créer des vidéos', '</div>', 'tl.from(".titre", { y: 80 })']
lc, tc = [], W(65)
for k, c in enumerate(CODE):
    sp, tc2 = tape(f"c4l{k}", c, tc, 0.03)
    lc.append(f'<div class="code-l"><i>{k + 1}</i>{sp}</div>')
    tc = tc2 + 0.08
S.append('<div class="carte sombre" id="code4" style="left: 150px; top: 330px; width: 760px; height: 400px; opacity: 0">'
         '<div class="haut"><span><span class="point-rec"></span>index.html</span><b>code</b></div><div class="code">' + "".join(lc) + "</div></div>")
entre_carte("code4", W(64) - 0.3, "gauche")
S.append('<div class="fleche-tuto" id="fl4">➜</div>')
pop("#fl4", W(69), "swoosh-court", 0.2)
video_carte("vid4", "assets/clips/nous4.mp4", 1080, 330, 690, 388, W(70), 25.8, S, cadre="sombre")
entre_carte("vid4", W(70), "droite")
L14 = ligne("La vidéo repose sur du code.", 0, 790, 70, couleur="#0F1A4F", align="center", w=1920, cle=True, accent="#1B37A5", parent=S)
dits(L14, [64, 68, 69, 70, 71, 72])
S.append('<div class="badge-claude" id="bc4"><img src="assets/img/logo-claude.svg" alt="" /><span>★★★★★</span></div>')
j(f'tl.fromTo("#bc4", {{ opacity: 0, scale: 0.4, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)", immediateRender: false }}, {r(W(74) - 0.1)});')
son(W(74) - 0.1, "scintille", 0.22)
punch(W(76), 600, 450, 1.06)
H.append('<div class="scene" id="sc4">' + "".join(S) + "</div>")
raccord_carte((1080, 330, 690, 388), "#2645B6", 25.3, "bleu", rayon=26)

# ================================================================ S5 (25,6 → 37,8) : bleu — deux outils : Remotion et HyperFrames ; du code en vraie vidéo
S = []
scene("sc5", 25.6, 37.8)
L15 = ligne("Deux outils", 0, 120, 110, align="center", w=1920, parent=S)
dits(L15, [86, 87])
S.append('<div class="carte claire outil" id="o-rem" style="left: 360px; top: 340px; opacity: 0"><div class="o-ico rem">▶</div><b>Remotion</b></div>')
S.append('<div class="carte claire outil" id="o-hf" style="left: 1100px; top: 340px; opacity: 0"><img src="assets/img/logo-heygen.png" alt="" class="o-ico" /><b>HyperFrames</b></div>')
entre_carte("o-rem", W(88) - 0.2, "gauche")
entre_carte("o-hf", W(90) - 0.2, "droite")
# du code qui devient de la vidéo : des symboles qui entrent dans une bande de film
S.append('<div class="bande-film" id="film5" style="left: 240px; width: 860px"></div>')
apparait("#film5", W(96) - 0.2, dy=40)
for k in range(10):
    gid = nid("sy")
    x0, y0 = 300 + (k * 97) % 600, 600 + (k * 53) % 110
    S.append(f'<div class="symbole" id="{gid}" style="left: {x0}px; top: {y0}px">{["</>", "{ }", ";", "=>", "()"][k % 5]}</div>')
    j(f'tl.fromTo("#{gid}", {{ opacity: 0, x: 0 }}, {{ opacity: 1, x: 0, duration: 0.2, immediateRender: false }}, {r(W(98) + 0.1 * k)});')
    j(f'tl.to("#{gid}", {{ x: {660 - x0}, y: {830 - y0}, scale: 0.3, opacity: 0, duration: 0.7, ease: "power2.in" }}, {r(W(98) + 0.1 * k + 0.2)});')
son(W(98), "swoosh-vol", 0.22)
j(f'tl.to("#film5", {{ x: -120, duration: 3, ease: "none" }}, {r(W(98))});')
L16 = ligne("Du code", 1180, 760, 70, parent=S)
L17 = ligne("en vraie vidéo.", 1180, 850, 70, cle=True, parent=S)
dits(L16, [99, 100]); dits(L17, [101, 102, 103])
sort([L16[0], L17[0], "film5"], W(104) - 0.2)
# on choisit HyperFrames
j(f'tl.to("#o-rem", {{ opacity: 0.25, scale: 0.85, filter: "blur(4px)", duration: 0.5 }}, {r(W(108))});')
j(f'tl.to("#o-hf", {{ x: -370, scale: 1.15, duration: 0.7, ease: "power3.inOut" }}, {r(W(108))});')
S.append('<div class="coche-grosse" id="ok5">✓</div>')
pop("#ok5", W(109), "cloche-succes" if False else "bonne-reponse", 0.22)
son(W(109), "impact-basse", 0.28)
H.append('<div class="scene" id="sc5">' + "".join(S) + "</div>")
raccord_flou(37.5, "sombre")

# ================================================================ S6 (37,8 → 44,6) : sombre — étape 1 : Claude Code, nouveau dossier « Mes vidéos »
S = []
scene("sc6", 37.8, 44.6)
etape("et1", 1, 150, 200, S)
pop("#et1", W(110) - 0.1, "impact-basse", 0.26)
L18 = ligne("Ouvre Claude Code", 150, 420, 70, parent=S)
L19 = ligne("crée un dossier", 150, 510, 70, parent=S)
dits(L18, [112, 113, 114]); dits(L19, [116, 117, 119])
corps6 = ('<div class="cc-tete"><img src="assets/img/logo-claude.svg" alt="" /><b>Claude Code</b></div>'
          '<div class="bureau"><div class="dossier-mini" id="dm6"><i></i><span id="dm6-n"></span></div></div>')
fenetre("win6", 1000, 200, 780, 560, "Claude Code", corps6, S)
entre_carte("win6", W(112) - 0.3, "droite")
curseur("cur6", 1500, 700, S)
apparait("#cur6", W(115), dy=20, d=0.3)
bouge("cur6", W(116), -260, -230, 0.7)
clic("cur6", W(118))
pop("#dm6", W(118) + 0.05, "pop-sec", 0.22)
nom_html, _ = tape("nom6", "Mes vidéos", W(126) - 0.2, 0.06)
j(f'document.getElementById("dm6-n").innerHTML = {nom_html!r};')
L20 = ligne("«\u00a0Mes\u00a0vidéos\u00a0»", 150, 640, 90, cle=True, parent=S)
dits(L20, [126])
mains6 = decoupe("mains", 1260, 760, 320, S, op=0)
j(f'tl.fromTo("#{mains6}", {{ opacity: 0, y: 120 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(W(123))});')
j(f'tl.to("#{mains6}", {{ y: 10, duration: 0.2, yoyo: true, repeat: 7, ease: "sine.inOut" }}, {r(W(126) - 0.2)});')
H.append('<div class="scene" id="sc6">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 44.3, "clair")

# ================================================================ S7 (44,6 → 62,3) : clair — le lien GitHub, l'installation, les autorisations
S = []
scene("sc7", 44.6, 62.3)
L21 = ligne("Donne le lien GitHub", 150, 160, 70, couleur="#0F1A4F", parent=S)
dits(L21, [130, 133, 134, 135])
msg_html, _ = tape("lien7", "github.com/heygen-com/hyperframes", W(135), 0.035)
corps7 = (f'<div class="bulle-user" id="bu7"><img src="assets/img/logo-github.svg" alt="" /><span>{msg_html}</span></div>'
          '<div class="cc-reponse" id="rep7"><img src="assets/img/logo-claude.svg" alt="" /><span>Je m\'en occupe :</span></div>')
fenetre("win7", 150, 290, 900, 300, "Claude Code", corps7, S, theme="sombre")
entre_carte("win7", W(130) - 0.3, "gauche")
apparait("#bu7", W(134) - 0.2, dy=20, d=0.3)
apparait("#rep7", W(139), dy=20, d=0.3)
TACHES = [("Lire le projet", 142), ("Préparer l'installation", 147), ("Configurer les outils", 152)]
ta7 = []
for k, (txt, i) in enumerate(TACHES):
    tid = tache(nid("ta"), txt, 1150, 300 + k * 100, S)
    ta7.append(tid)
    fait_tache(tid, W(i) - 0.1, 1.2)
sort(ta7, W(177) - 0.6, dy=-40)
recadre(W(141), -35)
S.append('<div class="progression" id="prog7"><div class="p-lab">Installation</div><div class="p-jauge"><i id="prog7-i"></i></div><b id="prog7-n">0 %</b></div>')
apparait("#prog7", W(160) - 0.3, dy=30)
j(f'tl.fromTo("#prog7-i", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {r(W(171) - W(160) + 0.6)}, ease: "power1.inOut", immediateRender: false }}, {r(W(160))});')
j(f'(() => {{ const o = {{ v: 0 }}; tl.to(o, {{ v: 100, duration: {r(W(171) - W(160) + 0.6)}, ease: "power1.inOut", onUpdate: () => {{ document.getElementById("prog7-n").textContent = Math.round(o.v) + " %"; }} }}, {r(W(160))}); }})();')
S.append('<div class="horloge" id="hor7"><i id="hor7-a"></i></div>')
apparait("#hor7", W(169) - 0.3, dy=20, d=0.3)
j(f'tl.to("#hor7-a", {{ rotation: 720, duration: 2.5, ease: "none" }}, {r(W(169) - 0.3)});')
L22 = ligne("quelques minutes", 1150, 760, 60, couleur="#0F1A4F", parent=S)
dits(L22, [170, 171])
recadre(W(158), 30)
# autorisation : la boîte de dialogue et le clic sur « Autoriser »
S.append('<div class="dialogue" id="dlg7"><b>Autoriser cette commande ?</b><span>npx hyperframes …</span>'
         '<div class="d-boutons"><i>Refuser</i><i class="ok" id="dlg7-ok">Autoriser</i></div></div>')
pop("#dlg7", W(177) - 0.3, "notif-positive", 0.2)
curseur("cur7", 1500, 980, S)
apparait("#cur7", W(177) - 0.2, dy=20, d=0.3)
bouge("cur7", W(178) - 0.3, -330, -330, 0.6)
clic("cur7", W(179) + 0.1, "#dlg7-ok")
j(f'tl.to("#dlg7", {{ opacity: 0, scale: 0.9, duration: 0.3 }}, {r(W(181))});')
j(f'tl.to("#cur7", {{ opacity: 0, duration: 0.2 }}, {r(W(181))});')
L23 = ligne("Accepte et attends.", 150, 660, 70, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S)
dits(L23, [177, 181, 182])
H.append('<div class="scene" id="sc7">' + "".join(S) + "</div>")
raccord_rideau("#0B0F24", 62.0, "sombre")

# ================================================================ S8 (62,3 → 77,3) : sombre — étape 2 : trois dossiers
S = []
scene("sc8", 62.3, 77.3)
etape("et2", 2, 150, 140, S)
pop("#et2", W(183) - 0.1, "impact-basse", 0.26)
L24 = ligne("On organise le projet", 150, 360, 66, parent=S)
dits(L24, [185, 186, 187, 188])
L25 = ligne("trois dossiers.", 150, 450, 100, cle=True, parent=S)
dits(L25, [194, 195])
DOS = [("Références", 196, "#5B78FF", 760), ("Assets", 206, "#7C92FF", 1130), ("Rendus", 214, "#3B5BEA", 1500)]
for k, (nom, i, col, x) in enumerate(DOS):
    fid = dossier(nid("do"), x, 620, nom, S, 1.0, col)
    j(f'tl.fromTo("#{fid}", {{ opacity: 0, y: 140, scale: 0.6 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.6)", immediateRender: false }}, {r(W(i) - 0.15)});')
    son(W(i) - 0.15, "pop-bulle", 0.26)
    punch(W(i) - 0.1, x + 130, 700, 1.05, d=0.7)
# ce qui entre dans chaque dossier
for k, src in enumerate(["assets/clips/nous1.mp4", "assets/clips/nous3.mp4", "assets/clips/nous5.mp4"]):
    vid = video_carte(nid("vr"), src, 560 + k * 140, 250 + k * 40, 220, 124, W(197), W(205), S, cadre="sombre")
    j(f'tl.fromTo("#{vid}", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }}, {r(W(197) + 0.15 * k)});')
    j(f'tl.to("#{vid}", {{ x: {870 - (560 + k * 140)}, y: {690 - (250 + k * 40)}, scale: 0.2, opacity: 0, duration: 0.6, ease: "power3.in" }}, {r(W(203) + 0.15 * k)});')
    son(W(203) + 0.15 * k, "swoosh-court", 0.16)
for k, (ico, dx) in enumerate([("🖼", 0), ("♪", 90), ("🖼", 180)]):
    gid = nid("as")
    S.append(f'<div class="icone-fichier" id="{gid}" style="left: {1110 + dx}px; top: 300px">{ico}</div>')
    pop("#" + gid, W(208) + 0.2 * k, "pop-sec", 0.16)
    j(f'tl.to("#{gid}", {{ x: {1240 - (1110 + dx)}, y: 390, scale: 0.3, opacity: 0, duration: 0.6, ease: "power3.in" }}, {r(W(212) + 0.12 * k)});')
mp4 = fichier(nid("fi"), 1590, 300, "MP4", S)
pop("#" + mp4, W(216), "pop-sec", 0.18)
j(f'tl.to("#{mp4}", {{ y: 390, scale: 0.4, opacity: 0, duration: 0.6, ease: "power3.in" }}, {r(W(218))});')
son(W(219), "bonne-reponse", 0.18)
H.append('<div class="scene" id="sc8">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 77.0, "clair")

# ================================================================ S9 (77,3 → 94,6) : clair — copier le style d'un créateur : l'analyse
S = []
scene("sc9", 77.3, 94.6)
L26 = ligne("La partie", 150, 140, 66, couleur="#0F1A4F", parent=S)
L27 = ligne("intéressante.", 150, 220, 120, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S)
dits(L26, [222, 223]); dits(L27, [224], son_cle="scintille")
mont = decoupe("monteur", 150, 470, 610, S, op=0)
j(f'tl.fromTo("#{mont}", {{ opacity: 0, x: -160, filter: "blur(10px) grayscale(1)" }}, {{ opacity: 1, x: 0, filter: "blur(0px) grayscale(1)", duration: 0.7, ease: "power3.out", immediateRender: false }}, {r(W(227) - 0.2)});')
L28 = ligne("le style d'un créateur", 560, 420, 60, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S)
dits(L28, [228, 229, 231, 233])
CLIPS = ["assets/clips/nous1.mp4", "assets/clips/nous2.mp4", "assets/clips/nous-vertical.mp4", "assets/clips/nous6.mp4", "assets/clips/nous7.mp4"]
cl_ids = []
for k, src in enumerate(CLIPS):
    x, y = 640 + k * 175, 560 + (k % 2) * 40
    vid = video_carte(nid("cc"), src, x, y, 150, 266, W(235), W(249), S, cadre="sombre")
    cl_ids.append(vid)
    j(f'tl.fromTo("#{vid}", {{ opacity: 0, y: 80, rotation: {(-1) ** k * 6} }}, {{ opacity: 1, y: 0, rotation: {(-1) ** k * 4}, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }}, {r(W(236) + 0.22 * k)});')
    son(W(236) + 0.22 * k, "pop-sec", 0.16)
fref = dossier(nid("do"), 1560, 760, "Références", S, 0.8, "#5B78FF")
S[-1] = S[-1].replace("<b>Références</b>", '<b style="color: #0F1A4F; text-shadow: none">Références</b>')
apparait("#" + fref, W(243) - 0.4, dy=40)
for k, vid in enumerate(cl_ids):
    x = 640 + k * 175
    j(f'tl.to("#{vid}", {{ x: {1640 - x}, y: {810 - (560 + (k % 2) * 40)}, scale: 0.15, opacity: 0, duration: 0.6, ease: "power3.in" }}, {r(W(245) + 0.1 * k)});')
son(W(245), "swoosh-vol", 0.2)
sort([L28[0]], W(248))
# l'analyse : un téléphone scanné et 5 critères qui se cochent
vid_a = video_carte("va9", "assets/clips/nous-vertical.mp4", 640, 370, 300, 533, W(249), 94.8, S, cadre="sombre")
apparait("#va9", W(249) - 0.2, dy=60)
S.append('<div class="scan" id="scan9" style="left: 640px; top: 370px"></div>')
j(f'tl.fromTo("#scan9", {{ y: 0, opacity: 0 }}, {{ y: 520, opacity: 1, duration: 1.4, ease: "none", repeat: 3, yoyo: true, immediateRender: false }}, {r(W(252))});')
son(W(252), "scanner", 0.2)
CRIT = [("Couleurs", 256, '<i class="pal" style="background:#1C3AAA"></i><i class="pal" style="background:#F1F3F8"></i><i class="pal" style="background:#0B0F24"></i>'),
        ("Animations", 258, '<i class="rebond"></i>'), ("Transitions", 260, '<i class="volet"></i>'), ("Textes", 262, '<em>Aa</em>'),
        ("Rythme", 265, '<i class="mini-onde"></i>')]
for k, (nom, i, deco) in enumerate(CRIT):
    rid = nid("cr")
    S.append(f'<div class="critere" id="{rid}" style="top: {370 + k * 105}px; opacity: 0"><span class="c-ok">✓</span><b>{nom}</b><span class="c-deco">{deco}</span></div>')
    j(f'tl.fromTo("#{rid}", {{ opacity: 0, x: 80, filter: "blur(10px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out", immediateRender: false }}, {r(W(i) - 0.1)});')
    son(W(i) - 0.1, "coche", 0.22)
recadre(W(250), -30)
H.append('<div class="scene" id="sc9">' + "".join(S) + "</div>")
raccord_carte((640, 370, 300, 533), "#0B0F24", 94.3, "sombre", rayon=26)

# ================================================================ S10 (94,6 → 110,4) : sombre — la création : le brief, créer, vérifier, exporter
S = []
scene("sc10", 94.6, 110.4)
L29 = ligne("Place à la", 150, 140, 70, parent=S)
L30 = ligne("création !", 150, 230, 140, cle=True, parent=S)
dits(L29, [274, 275, 276]); dits(L30, [277], son_cle="impact-basse")
CHAMPS = [("Sujet", "L'hypothèse de Riemann", 285), ("Durée", "60 secondes", 290), ("Texte", "Les titres et les chiffres", 292), ("Résultat", "Vertical, style bleu", 297)]
rows = []
for k, (lab, val, i) in enumerate(CHAMPS):
    sp, _ = tape(f"ch{k}", val, W(i) + 0.1, 0.04)
    rows.append(f'<div class="champ" style="top: {100 + k * 92}px"><span>{lab}</span><b>{sp}</b></div>')
S.append('<div class="carte claire" id="brief" style="left: 150px; top: 440px; width: 820px; height: 500px; opacity: 0"><div class="label">Ta demande à Claude</div>' + "".join(rows) + "</div>")
entre_carte("brief", W(280) - 0.3, "gauche")
PIPE = [("Créer avec HyperFrames", 305), ("Vérifier le rendu", 311), ("Exporter le MP4", 316)]
for k, (txt, i) in enumerate(PIPE):
    tid = tache(nid("ta"), txt, 1100, 300 + k * 100, S, theme="sombre")
    fait_tache(tid, W(i) - 0.15, 0.9)
recadre(W(304), -35)
S.append('<div class="anneau-rendu" id="ar10"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="84" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="14" />'
         '<circle id="ar10-c" cx="100" cy="100" r="84" fill="none" stroke="#9DB0FF" stroke-width="14" stroke-linecap="round" stroke-dasharray="528" stroke-dashoffset="528" transform="rotate(-90 100 100)" /></svg><b id="ar10-n">0 %</b></div>')
apparait("#ar10", W(311) - 0.2, dy=30)
j(f'tl.to("#ar10-c", {{ strokeDashoffset: 0, duration: 3.2, ease: "power1.inOut" }}, {r(W(311))});')
j(f'(() => {{ const o = {{ v: 0 }}; tl.to(o, {{ v: 100, duration: 3.2, ease: "power1.inOut", onUpdate: () => {{ document.getElementById("ar10-n").textContent = Math.round(o.v) + " %"; }} }}, {r(W(311))}); }})();')
f10 = fichier(nid("fi"), 1500, 760, "MP4", S)
fr10 = dossier(nid("do"), 1100, 780, "Rendus", S, 0.85, "#3B5BEA")
apparait("#" + fr10, W(320) - 0.4, dy=40)
pop("#" + f10, W(318), "pop-sec", 0.2)
j(f'tl.to("#{f10}", {{ x: -330, y: 40, scale: 0.35, opacity: 0, duration: 0.7, ease: "power3.in" }}, {r(W(322))});')
son(W(323) + 0.2, "bonne-reponse", 0.2)
H.append('<div class="scene" id="sc10">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 110.1, "bleu")

# ================================================================ S11 (110,4 → 118,2) : bleu — et voilà : Claude écrit, HyperFrames transforme, tu récupères
S = []
scene("sc11", 110.4, 118.2)
L31 = ligne("Et voilà !", 0, 110, 120, align="center", w=1920, cle=True, parent=S)
dits(L31, [324, 325], son_cle="impact-basse")
CH = [("logo-claude.svg", "Claude écrit le code", 327, 160), ("logo-heygen.png", "HyperFrames le transforme", 331, 700)]
for k, (logo, txt, i, x) in enumerate(CH):
    cid = nid("ch")
    S.append(f'<div class="carte claire chaine" id="{cid}" style="left: {x}px; top: 380px; opacity: 0"><img src="assets/img/{logo}" alt="" /><b>{txt}</b></div>')
    entre_carte(cid, W(i) - 0.25, "bas")
    if k:
        S.append(f'<div class="fleche-tuto" id="flc{k}" style="left: {x - 110}px; top: 450px">➜</div>')
        pop(f"#flc{k}", W(i) - 0.4, None)
S.append('<div class="fleche-tuto" id="flc2" style="left: 1150px; top: 450px">➜</div>')
pop("#flc2", W(335), None)
video_carte("vid11", "assets/clips/nous1.mp4", 1270, 330, 520, 292, W(335), 118.4, S, cadre="sombre")
entre_carte("vid11", W(335), "droite")
f11 = fichier(nid("fi"), 1430, 700, "MP4", S)
pop("#" + f11, W(339), "power-up", 0.2)
j(f'tl.to("#{f11}", {{ y: 20, duration: 0.3, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {r(W(339) + 0.3)});')
L32 = ligne("prêt à être utilisé.", 0, 860, 70, align="center", w=1920, parent=S)
dits(L32, [342, 343, 344, 345])
H.append('<div class="scene" id="sc11">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 117.9, "clair")

# ================================================================ S12 (118,2 → 125,9) : clair — des modifications en discutant, sans tout recommencer
S = []
scene("sc12", 118.2, 125.9)
L33 = ligne("Le plus", 150, 140, 66, couleur="#0F1A4F", parent=S)
L34 = ligne("intéressant ?", 150, 220, 110, couleur="#1B37A5", parent=S)
dits(L33, [346, 347]); dits(L34, [348])
corps12 = ('<div class="bulle-user b2" id="b12a"><span>Mets le titre en bleu</span></div>'
           '<div class="bulle-user b2" id="b12b"><span>Ajoute une musique calme</span></div>')
fenetre("win12", 150, 400, 760, 330, "Claude Code", corps12, S)
entre_carte("win12", W(352) - 0.3, "gauche")
apparait("#b12a", W(355) - 0.1, dy=20, d=0.3)
son(W(355) - 0.1, "notif-magique", 0.18)
S.append('<div class="carte sombre mini-video" id="mv12"><div class="mv-titre" id="mv12-t">MA VIDÉO</div><div class="mv-barre"></div><i class="note" id="mv12-n">♪</i></div>')
entre_carte("mv12", W(353), "droite")
j(f'tl.to("#mv12-t", {{ color: "#5B78FF", duration: 0.4 }}, {r(W(358))});')
son(W(358), "scintille", 0.2)
apparait("#b12b", W(359), dy=20, d=0.3)
pop("#mv12-n", W(360) + 0.2, "pop-bulle", 0.18)
c12 = puce("Tout recommencer à zéro", 1120, 820, sombre=False, parent=S)
montre_puce(c12, W(363))
barre_puce(c12, W(367))
L35 = ligne("en discutant avec Claude.", 150, 790, 60, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S)
dits(L35, [357, 358, 359, 360])
H.append('<div class="scene" id="sc12">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 125.6, "bleu")

# ================================================================ S13 (125,9 → 130,6) : bleu — abonne-toi
S = []
scene("sc13", 125.9, DUREE)
L36 = ligne("Apprends cette méthode :", 0, 260, 76, align="center", w=1920, parent=S)
dits(L36, [371, 374, 375])
S.append('<div class="abonne" id="ab13"><span id="ab13-a">S\'abonner</span><span id="ab13-b">Abonné ✓</span><i class="cloche" id="cl13">🔔</i></div>')
pop("#ab13", W(376) - 0.2, "pop-sec", 0.22)
curseur("cur13", 1240, 760, S)
apparait("#cur13", W(376) - 0.1, dy=20, d=0.3)
bouge("cur13", W(376), -230, -220, 0.5)
clic("cur13", W(377) + 0.1, "#ab13")
j(f'tl.to("#ab13", {{ backgroundColor: "#FFFFFF", color: "#1C3AAA", duration: 0.25 }}, {r(W(377) + 0.15)});')
j(f'tl.to("#ab13-a", {{ opacity: 0, duration: 0.15 }}, {r(W(377) + 0.15)});')
j(f'tl.to("#ab13-b", {{ opacity: 1, duration: 0.2 }}, {r(W(377) + 0.2)});')
j(f'tl.to("#cl13", {{ rotation: 18, duration: 0.12, yoyo: true, repeat: 7, ease: "sine.inOut" }}, {r(W(377) + 0.3)});')
son(W(377) + 0.3, "cloche-succes" if False else "notif-positive", 0.24)
L37 = ligne("abonne-toi !", 0, 640, 150, align="center", w=1920, cle=True, parent=S)
dits(L37, [376], son_cle="impact-basse")
for k, (x, y, d) in enumerate([(180, 160, 120), (1650, 240, 90), (1500, 800, 130), (300, 780, 80)]):
    oid = orbe(x, y, d, S, teinte="clair")
    pop("#" + oid, 126.1 + 0.2 * k, None)
    derive("#" + oid, 126.5 + 0.2 * k, DUREE, amp=24, per=3.8)
H.append('<div class="scene" id="sc13">' + "".join(S) + "</div>")
