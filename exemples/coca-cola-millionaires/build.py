# -*- coding: utf-8 -*-
"""Génère index.html du projet HyperFrames coca-cola-millionaires (format sombre).
python videos/coca-cola-millionaires/build.py
Images : projets/coca-cola-millionaires/assets/img/NN.png, voix : assets/vo.mp3, mots : transcript.json

Caméra copiée de la référence ReCode « painter hole » (mesurée image par image, voir references/viral-library/recode-painter-hole.md) :
- un mouvement par phrase : part d'un coup et freine (expo.out, 1 s), poussée +6 à +10 % vers un point d'intérêt,
  ou panoramique d'un point à l'autre, parfois un petit recul ;
- entre deux mouvements : dérive très lente (+0,5 %/s), pas de tremblement ;
- changement d'image : fondu de 0,1 s ; rendu 60 i/s.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = ROOT / "projets" / "coca-cola-millionaires"   # dossier HyperFrames (copie de modele-projet/ + images + voix)
words = json.loads((PROJ / "transcript.json").read_text(encoding="utf-8"))

VO = 89.2
T = round(VO + 0.3, 2)
W, H = 1080, 1920

# (image, début en s, points d'intérêt (fx, fy) visités par la caméra, dans l'ordre)
SHOTS = [
    ("01", 0.00, [(.32, .28), (.70, .50)]),
    ("02", 3.84, [(.30, .65), (.60, .35)]),
    ("03", 6.88, [(.55, .45)]),
    ("04", 9.84, [(.45, .40)]),
    ("05", 11.28, [(.68, .40)]),
    ("06", 12.40, [(.50, .45)]),
    ("07", 13.84, [(.25, .30), (.55, .50)]),
    ("08", 16.24, [(.50, .45)]),
    ("09", 18.72, [(.30, .30), (.60, .55)]),
    ("10", 20.88, [(.50, .30), (.55, .18)]),
    ("11", 23.68, [(.50, .40)]),
    ("12", 25.92, [(.30, .30), (.65, .40)]),
    ("13", 28.40, [(.70, .25), (.25, .35), (.85, .55)]),
    ("14", 31.16, [(.50, .45), (.65, .35)]),
    ("15", 33.04, [(.35, .45)]),
    ("16", 35.20, [(.40, .30), (.70, .60)]),
    ("17", 38.32, [(.40, .45)]),
    ("18", 41.36, [(.45, .35)]),
    ("19", 42.56, [(.50, .55)]),
    ("20", 44.96, [(.30, .60), (.60, .30), (.40, .45)]),
    ("21", 49.92, [(.50, .40), (.70, .30)]),
    ("22", 52.56, [(.40, .40)]),
    ("23", 55.04, [(.50, .40)]),
    ("24", 57.60, [(.50, .55), (.50, .25), (.50, .40)]),
    ("25", 60.88, [(.50, .55), (.70, .18)]),
    ("26", 65.04, [(.50, .40), (.50, .25)]),
    ("27", 68.56, [(.50, .30), (.30, .60)]),
    ("28", 72.08, [(.50, .35)]),
    ("29", 74.24, [(.35, .35), (.60, .20)]),
    ("30", 76.36, [(.50, .45), (.50, .30)]),
    ("31", 80.20, [(.50, .60), (.50, .25)]),
    ("32", 82.64, [(.35, .35), (.55, .30)]),
    ("33", 85.60, [(.25, .35)]),
    ("34", 87.88, [(.50, .30)]),
]
FILES = [s[0] for s in SHOTS]
STARTS = [s[1] for s in SHOTS]
ENDS = STARTS[1:] + [T]

# ---- débuts de phrase (ponctuation) = instants des mouvements de caméra ----
phr, new = [], True
for w in words:
    if new:
        phr.append(round(w["start"], 2))
    new = w["text"][-1] in ".?!,:"

REST = 1.08          # agrandissement de départ : marge pour glisser sans zoomer
MOVE = 1.8           # durée d'un mouvement, ease sine.inOut : démarre et s'arrête en douceur (retour de l'utilisateur : « trop vite, agressif, il faut qu'il aille doucement, 4/10 »)
DRIFT = 0.005        # dérive lente par seconde entre deux mouvements
# La référence ne zoome pas à chaque phrase : glissements seuls, poussées, reculs, et des moments sans mouvement.
KINDS = ["push", "push", "out", "push", "out", "push"]   # un zoom à chaque phrase : avancées et reculs, jamais rien
SHAKE_EVERY = 3      # un petit tremblement amorti sur un mouvement sur trois


def place(s, fx, fy):
    """Translation (px) qui amène le point (fx, fy) vers le centre à l'échelle s, sans montrer le bord."""
    m_x, m_y = (s - 1) * W / 2, (s - 1) * H / 2
    x = max(-m_x, min(m_x, (0.5 - fx) * W * s))
    y = max(-m_y, min(m_y, (0.5 - fy) * H * s))
    return round(x, 1), round(y, 1)


def shake(t0):
    """Tremblement amorti visible (9 px, 5 Hz, 0,7 s), un point par image à 60 i/s, puis retour à 0."""
    import math
    pts = []
    for k in range(42):
        t = k / 60
        env = math.exp(-4.5 * t)
        pts.append([round(t0 + t, 4), round(9.0 * env * math.sin(2 * math.pi * 5.0 * t), 2),
                    round(7.0 * env * math.sin(2 * math.pi * 5.6 * t + 1.1), 2),
                    round(0.35 * env * math.sin(2 * math.pi * 4.2 * t + .5), 3)])
    pts.append([round(t0 + 0.7, 4), 0, 0, 0])
    return pts


# Retour de l'utilisateur : trop de zooms, tremblement violent. Donc : un seul zoom doux par image (avancée ou recul, à tour de rôle),
# et seulement 2 moments forts dans toute la vidéo : un zoom rapide + un tremblement lent et léger.
SOFT = 0.06                       # amplitude du zoom doux
# Zooms rapides ciblés : image -> [(instant du mot, point visé fx, fy, zoom ajouté, tremblement lent ?)]
# (studio de review r1 du 2026-12-17 : $19 au début, les gens, une autre personne, le panneau SHARE $19)
HITS = {
    1: [(2.40, .755, .525, .12, True)],    # « nineteen » : déplacement rapide vers le panneau $19 + tremblement
    2: [(6.00, .35, .62, .12, False)],     # « rich » : zoom rapide vers les gens
    3: [(8.72, .85, .42, .12, True)],      # « Nobody had money » : zoom rapide vers une autre personne + tremblement
    11: [(24.72, .50, .40, .10, False)],   # « Coca-Cola »
    13: [(29.76, .885, .61, .12, False)],  # « nineteen » : zoom vers le panneau SHARE $19
    25: [(64.08, .50, .55, .10, False)],   # « millionaires »
}
STILL = {8}                       # images laissées normales : ni zoom ni dérive (studio r1 : « pas besoin de zoom ici »)


def slow_shake(t0):
    """Tremblement lent et léger (2 Hz, 4 px, 1,4 s, amorti), un point par image à 60 i/s, puis retour à 0."""
    import math
    pts = []
    for k in range(84):
        t = k / 60
        env = math.exp(-2.2 * t)
        pts.append([round(t0 + t, 4), round(4.0 * env * math.sin(2 * math.pi * 2.0 * t), 2),
                    round(3.0 * env * math.sin(2 * math.pi * 2.3 * t + 1.1), 2),
                    round(0.12 * env * math.sin(2 * math.pi * 1.7 * t + .5), 3)])
    pts.append([round(t0 + 1.4, 4), 0, 0, 0])
    return pts


MOVES, SHAKES = {}, {}   # n° image -> [(t, durée, scale, x, y, ease)] ; tremblements
# Zoom doux sur place vers le point principal (traduit en translation équivalente, origine au centre),
# puis, aux mots clés, zoom rapide qui va vers le point visé.


def toward(s, fx, fy):
    """Translation qui équivaut à zoomer d'un facteur s vers le point (fx, fy), sans montrer le bord."""
    x, y = (1 - s) * (fx - 0.5) * W, (1 - s) * (fy - 0.5) * H
    m_x, m_y = (s - 1) * W / 2, (s - 1) * H / 2
    return round(max(-m_x, min(m_x, x)), 1), round(max(-m_y, min(m_y, y)), 1)


for n, (f, s0, pts) in enumerate(SHOTS):
    e, i = ENDS[n], n + 1
    fx, fy = pts[0]
    if i in STILL:
        MOVES[i], SHAKES[i] = [(round(s0, 2), 0, 1.0, 0, 0, "")], []
        continue
    d = min(MOVE, e - s0 - 0.2)
    if HITS.get(i):
        d = min(d, HITS[i][0][0] - s0 - 0.15)   # le zoom doux finit avant le zoom rapide (jamais deux tweens en même temps)
    d = round(max(d, 0.4), 2)
    a0, a1 = (REST, REST + SOFT) if n % 2 == 0 else (REST + SOFT, REST)
    mv = [(round(s0, 2), 0, a0, *toward(a0, fx, fy), ""), (round(s0 + 0.05, 2), d, a1, *toward(a1, fx, fy), "sine.inOut")]
    sh = []
    for (t, hx, hy, add, shk) in HITS.get(i, []):
        sc = round(a1 + add, 3)
        mv.append((t, 0.45, sc, *toward(sc, hx, hy), "power2.out"))
        if shk:
            sh += slow_shake(t)
    MOVES[i], SHAKES[i] = mv, sh

# ---- sous-titres : groupes de 1 à 3 mots, coupés à la ponctuation ----
chunks, cur = [], []
for w in words:
    cur.append(w)
    if w["text"][-1] in ".?!," or len(cur) >= 3:
        chunks.append(cur)
        cur = []
if cur:
    chunks.append(cur)
CAPS = [[[round(w["start"], 2), w["text"]] for w in c] for c in chunks]
CAPS_END = round(words[-1]["end"] + 0.15, 2)

imgs = "\n".join(
    f'<div class="wr" id="w{n+1}" style="z-index:{n+1}"><img class="im" id="i{n+1}" src="assets/img/{FILES[n]}.png"></div>'
    for n in range(len(SHOTS)))

html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>The $19 Shares</title>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Inter";src:url("assets/fonts/Inter-Var.woff2") format("woff2");font-weight:100 900}}
*{{box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:Inter,sans-serif}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}}
#stage{{position:absolute;inset:0}}
.wr{{position:absolute;inset:0;opacity:0;transform-origin:50% 50%}}
.im{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;transform-origin:50% 50%}}
#vig{{position:absolute;inset:0;z-index:50;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%);pointer-events:none}}
#caps{{position:absolute;left:60px;right:60px;top:1340px;height:200px;z-index:60}}
.chunk{{position:absolute;inset:0;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:0 18px;opacity:0;visibility:hidden}}
.w{{font-size:64px;font-weight:700;color:#fff;letter-spacing:-.5px;opacity:0;display:inline-block;
   text-shadow:0 0 10px rgba(0,0,0,.95),0 3px 8px rgba(0,0,0,.95),0 0 3px #000;-webkit-text-stroke:2px rgba(0,0,0,.65);paint-order:stroke fill}}
#fade{{position:absolute;inset:0;z-index:90;background:#000;opacity:0;pointer-events:none}}
</style></head><body>
<div id="root" data-composition-id="coca-cola-millionaires" data-start="0" data-duration="{T}" data-width="1080" data-height="1920" data-fps="60">
<audio id="vo" src="assets/vo.mp3" data-start="0" data-duration="{VO}" data-track-index="10" data-volume="1"></audio>
<div id="stg" class="clip" data-start="0" data-duration="{T}" data-track-index="1"><div id="stage">
{imgs}
</div></div>
<div id="vgl" class="clip" data-start="0" data-duration="{T}" data-track-index="2"><div id="vig"></div></div>
<div id="capl" class="clip" data-start="0" data-duration="{T}" data-track-index="3"><div id="caps"></div></div>
<div id="fdl" class="clip" data-start="0" data-duration="{T}" data-track-index="4"><div id="fade"></div></div>
</div>
<script>
const T={T}, tl=gsap.timeline({{paused:true}});
const STARTS={json.dumps(STARTS)}, ENDS={json.dumps(ENDS)}, MOVES={json.dumps(MOVES)};
const REST={REST}, DRIFT={DRIFT}, SHAKES={json.dumps(SHAKES)}, STILL={json.dumps(sorted(STILL))};
/* caméra façon ReCode : un zoom doux par image (avancée ou recul, sine.inOut 1,8 s), 2 zooms rapides (mots clés), sans tremblement ni déplacement, dérive lente ; fondu de 0,1 s entre images */
STARTS.forEach((s,n)=>{{
  const w='#w'+(n+1), im='#i'+(n+1), e=ENDS[n];
  tl.set(w,{{opacity:1,scale:1}},s);
  if(n>0) tl.fromTo(w,{{opacity:0}},{{opacity:1,duration:.1,ease:'none'}},s);
  if(!STILL.includes(n+1)) tl.fromTo(w,{{scale:1}},{{scale:1+DRIFT*(e-s+.2),duration:e-s+.2,ease:'none'}},s);
  MOVES[n+1].forEach(m=>m[1]===0?tl.set(im,{{scale:m[2],x:m[3],y:m[4]}},0):tl.to(im,{{scale:m[2],x:m[3],y:m[4],duration:m[1],ease:m[5]}},m[0]));
  SHAKES[n+1].forEach(q=>tl.set(w,{{x:q[1],y:q[2],rotation:q[3]}},q[0]));
  if(n<STARTS.length-1) tl.set(w,{{opacity:0}},e+.12);
}});
/* sous-titres mot à mot */
const CAPS={json.dumps(CAPS)};
const capsEl=document.getElementById('caps');
const chunks=CAPS.map((c,i)=>{{
  const el=document.createElement('div');el.className='chunk';el.id='c'+i;
  const ids=c.map((tk,j)=>{{const s=document.createElement('span');s.className='w';s.id='c'+i+'w'+j;s.textContent=tk[1];el.appendChild(s);return {{t:tk[0],id:s.id}}}});
  capsEl.appendChild(el);return {{el:'#c'+i,toks:ids}};
}});
chunks.forEach((c,i)=>{{
  tl.set(c.el,{{autoAlpha:1}},Math.max(0,c.toks[0].t-.04));
  c.toks.forEach(k=>tl.fromTo('#'+k.id,{{opacity:0,y:14,scale:.92}},{{opacity:1,y:0,scale:1,duration:.18,ease:'power2.out'}},Math.max(0,k.t-.04)));
  const nx=chunks[i+1];
  tl.set(c.el,{{autoAlpha:0}},nx?nx.toks[0].t-.05:{CAPS_END});
}});
tl.to('#fade',{{opacity:1,duration:.3,ease:'none'}},T-.3);
window.__timelines=window.__timelines||{{}};window.__timelines['coca-cola-millionaires']=tl;
</script></body></html>
"""
(PROJ / "index.html").write_text(html, encoding="utf-8")
nm = sum(len(v) for v in MOVES.values())
print("index.html écrit,", len(chunks), "groupes de sous-titres,", len(SHOTS), "images,", nm, "mouvements, durée", T)
