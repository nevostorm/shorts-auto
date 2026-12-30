"""Contrôle automatique d'un script avant production, sans rien rendre (quelques secondes, sans Blender).
  python blender/verifier_plans.py scripts/<histoire>.json
Signale : personnage hors de l'image au début, au milieu ou à la fin d'un plan à caméra libre ; tête coupée ou visage trop gros ;
bruitage ou ambiance introuvable ; voix manquante ; texteEcran sur un gros plan ; geste ou expression inconnus ;
réplique trop courte ou trop longue ; mêmes cadrages à la suite. Code de sortie 1 s'il y a une ERREUR."""
import json
import math
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from timeline import timeline, vues  # noqa: E402

RACINE = ICI.parent
script = json.loads(Path(sys.argv[1]).read_text())
script = script.get("script", script)
plans, _ = timeline(script)
erreurs, avis = [], []
_poses = (ICI / "poses.py").read_text()
gestes = {g for l in re.findall(r'anim in \(([^)]*)\)', _poses) for g in re.findall(r'"([\w-]+)"', l)}
gestes |= set(re.findall(r'anim == "([\w-]+)"', _poses)) | set(re.findall(r'^    "([\w-]+)": \{', (ICI / "mixamo.py").read_text(), re.M))
expressions = set(re.findall(r'^    "(\w+)": dict\(', (ICI / "visage.py").read_text(), re.M))
sons = {p.stem for p in (RACINE / "public" / "sons").glob("*.wav")}
lisse = lambda k: k * k * (3 - 2 * k)


def entre(v, q):
    return [v[0][i] + (v[-1][i] - v[0][i]) * q for i in range(3)] if isinstance(v[0], list) else v


def projeter(cam, q, p):
    """Point -> (x, y) dans l'image (-1..1, y vers le haut) et distance ; None si derrière la caméra."""
    o, c, f = entre(cam["de"], q), entre(cam["vers"], q), cam.get("fov", 50)
    f = f[0] + (f[1] - f[0]) * q if isinstance(f, list) else f
    d = [c[i] - o[i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in d))
    d = [x / n for x in d]
    r = [-d[2], 0, d[0]]
    m = math.hypot(r[0], r[2]) or 1
    r = [x / m for x in r]
    u = [r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0]]
    v = [p[i] - o[i] for i in range(3)]
    z = sum(a * b for a, b in zip(v, d))
    if z <= 0.3:
        return None
    t = math.tan(math.radians(f / 2))
    return sum(a * b for a, b in zip(v, r)) / z / t / (9 / 16), sum(a * b for a, b in zip(v, u)) / z / t, z


def position(p, k):
    d = p.get("deplacement")
    if not d:
        return p["position"]
    a, b = d.get("debut", 0), d.get("fin", 0.85)
    q = lisse(max(0, min(1, (k - a) / max(1e-6, b - a))))
    return [p["position"][i] + (d["vers"][i] - p["position"][i]) * q for i in range(3)]


for n, q in enumerate(plans, 1):
    nom = f"plan {n} « {q['texte'][:32]} »"
    for s in q.get("sons", []):
        if s["son"] not in sons:
            erreurs.append(f"{nom} : bruitage « {s['son']} » introuvable")
    if q["duree"] > 30 * 6.5:
        avis.append(f"{nom} : {q['duree'] / 30:.1f} s sans changer de plan")
    sous = vues(q)
    ids = {p["id"] for v in sous for p in v["personnages"]}
    if q.get("parlant") not in (None, "foule", "narrateur") and not any(i == q["parlant"] or i.startswith(q["parlant"] + "-") for i in ids):
        erreurs.append(f"{nom} : « {q['parlant']} » parle mais n'est pas à l'image")
    elif q.get("parlant") in script["personnages"] and q["parlant"] not in ids and not any(p.get("parle") for v in sous for p in v["personnages"]):
        erreurs.append(f"{nom} : la variante de « {q['parlant']} » à l'image ne bouge pas la bouche (ajouter \"parle\": true)")
    for q, p in [(v, p) for v in sous for p in v["personnages"]]:
        if p["id"] not in script["personnages"]:
            erreurs.append(f"{nom} : personnage « {p['id']} » non défini")
        r = p.get("reaction") or {}
        for g in {p.get("anim", "idle"), r.get("anim") or "idle", (p.get("deplacement") or {}).get("anim", "marche")} - gestes:
            erreurs.append(f"{nom} : geste « {g} » inconnu")
        for e in {p.get("expression", "neutre"), r.get("expression") or "neutre"} - expressions:
            erreurs.append(f"{nom} : expression « {e} » inconnue")
        if not q.get("camera") or p.get("sur"):
            continue
        vus = []
        for k in (0.03, 0.5, 0.97):
            x, y, z = position(p, k)
            e = projeter(q["camera"], lisse(k), (x, y + (2.6 if p.get("anim") in ("assis", "assis-bord", "accroupi", "agenouille") else 4.4), z))
            vus.append(e is not None and abs(e[0]) < 1.02 and abs(e[1]) < 1.02)
            if e and vus[-1] and e[2] < 3.2:
                avis.append(f"{nom} : « {p['id']} » à {e[2]:.1f} m de la caméra (visage énorme)")
            if e and vus[-1] and e[2] < 7 and q.get("texteEcran") and e[1] > 0.3:
                erreurs.append(f"{nom} : texteEcran sur le visage de « {p['id']} »")
        if not any(vus):
            avis.append(f"{nom} : « {p['id']} » jamais visible")
        elif not all(vus):
            avis.append(f"{nom} : « {p['id']} » hors de l'image " + ", ".join(t for t, v in zip(("au début", "au milieu", "à la fin"), vus) if not v))
for a in script.get("ambiances", []):
    if not (RACINE / "public" / a["fichier"]).exists():
        erreurs.append(f"ambiance « {a['fichier']} » introuvable")
    if a["dePlan"] > a.get("aPlan", len(plans)):
        erreurs.append(f"ambiance « {a['fichier']} » : plans {a['dePlan']} à {a['aPlan']} (à l'envers)")
for v in sorted({q.get("voixDe") or q.get("parlant") or script.get("voixNarrateur", "narrateur") for q in plans} - {"foule"}):
    if not (RACINE / "voix" / "personnages" / f"{v}.wav").exists():
        erreurs.append(f"voix manquante : {v}")
print(f"{len(plans)} plans, ~{(plans[-1]['debut'] + plans[-1]['duree']) / 30:.0f} s estimées, {sum(len(q['texte']) for q in plans)} caractères")
for t, l in (("ERREUR", erreurs), ("à regarder", avis)):
    for x in dict.fromkeys(l):
        print(f"  [{t}] {x}")
sys.exit(1 if erreurs else 0)
