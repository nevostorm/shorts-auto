"""
Rendu Blender d'un morceau de vidéo (une machine de la chaîne GitHub Actions) : images globales debut..fin.

  python blender/morceau.py decouper <props.json> <n morceaux>
      -> JSON [{"i", "debut", "fin"}, …] : morceaux contigus ÉQUILIBRÉS en temps estimé (décor, personnages),
         pas en nombre d'images (une classe ou une place avec foule coûte ~2 fois une chambre).
  python blender/morceau.py rendre <props.json> <debut> <fin> <dossier> [--ech 8] [--res 1] …
      -> <dossier>/<image globale, 5 chiffres>.png (1080×1920, SANS textes) + <dossier>/temps-<debut>.json
         Les images déjà présentes sont sautées (relance après coupure).
  Réglage par défaut = réglage retenu à l'étape 2 : 1080p natif, 8 échantillons, débruitage OIDN (ACCURATE).
  Les textes (sous-titres, texteEcran, flash) sont ajoutés ensuite par Remotion (composition Short, prop « fond »).
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Coût relatif d'une image selon le décor (mesures de l'étape 3 et de mesurer ci-dessous, 1080p 8 éch.) ;
# décor absent = 1. Chaque personnage du plan ajoute COUT_PERSO.
COUT_DECOR = json.loads((Path(__file__).parent / "couts.json").read_text()) if (Path(__file__).parent / "couts.json").exists() else {}
COUT_PERSO = 0.03
COUT_PLAN = 3.0  # mise en place d'un plan (construction du décor, visages), en « images »


def _timeline(script):
    from timeline import timeline  # sans bpy : le découpage tourne sur une machine sans Blender
    return timeline(script)


def cout_image(plan):
    return COUT_DECOR.get(plan["decor"], 1.0) + COUT_PERSO * len(plan.get("personnages", []))


def decouper(script, n):
    plans, _ = _timeline(script)
    couts = []
    for p in plans:
        c = cout_image(p)
        couts += [c] * p["duree"]
        couts[p["debut"]] += COUT_PLAN * c
    total = len(couts)
    n = max(1, min(n, total))
    cible = sum(couts) / n
    morceaux, debut, acc = [], 0, 0.0
    for f, c in enumerate(couts):
        acc += c
        reste_m = n - len(morceaux) - 1
        if reste_m > 0 and acc >= cible * (len(morceaux) + 1) and total - f - 1 >= reste_m:
            morceaux.append({"i": len(morceaux), "debut": debut, "fin": f})
            debut = f + 1
    morceaux.append({"i": len(morceaux), "debut": debut, "fin": total - 1})
    return morceaux, total


def decouper_plage(script, plages, n):
    """Retouche : découpe des plages d'images [(a, b), …] (plans refaits) en ~n morceaux contigus."""
    total = sum(b - a + 1 for a, b in plages)
    morceaux = []
    for a, b in plages:
        long = b - a + 1
        k = max(1, min(long, round(n * long / total)))
        taille = -(-long // k)
        for d in range(a, b + 1, taille):
            morceaux.append({"i": len(morceaux), "debut": d, "fin": min(d + taille - 1, b)})
    return morceaux


def rendre(script, debut, fin, dossier, reg):
    import plan as P
    plans, _ = P.timeline(script)
    dossier.mkdir(parents=True, exist_ok=True)
    journal = {"debut": debut, "fin": fin, "reglages": reg, "plans": []}
    t_tot = time.time()
    for n, p in enumerate(plans, start=1):
        a, b = max(debut, p["debut"]), min(fin, p["debut"] + p["duree"] - 1)
        if a > b:
            continue
        a_faire = [g for g in range(a, b + 1) if not (dossier / f"{g:05d}.png").exists()]
        if not a_faire:
            continue
        t0 = time.time()
        r = P.RenduPlan(script, n, reg)
        temps = []
        for g in a_faire:
            dt = r.rendre(g - p["debut"], dossier / f"{g:05d}.png")
            temps.append(round(dt, 1))
            print(f"plan {n} ({p['decor']}) image {g} [{debut}-{fin}] : {dt:.1f} s", flush=True)
        journal["plans"].append({"plan": n, "decor": p["decor"], "images": [a_faire[0], a_faire[-1]],
                                 "construction_s": round(r.t_construction, 1), "total_s": round(time.time() - t0, 1),
                                 "temps_s": temps})
    journal["total_s"] = round(time.time() - t_tot, 1)
    (dossier / f"temps-{debut:05d}.json").write_text(json.dumps(journal, indent=1))
    manquantes = [g for g in range(debut, fin + 1) if not (dossier / f"{g:05d}.png").exists()]
    if manquantes:
        raise SystemExit(f"images manquantes : {manquantes[:10]}…")
    print(f"morceau {debut}-{fin} : {fin - debut + 1} images en {journal['total_s']:.0f} s")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("decouper")
    d.add_argument("props")
    d.add_argument("n", type=int)
    r = sp.add_parser("rendre")
    r.add_argument("props")
    r.add_argument("debut", type=int)
    r.add_argument("fin", type=int)
    r.add_argument("dossier")
    r.add_argument("--ech", type=int, default=0)  # 0 = champ « echantillons » du script, sinon 8
    r.add_argument("--res", type=float, default=1.0)
    r.add_argument("--seuil", type=float, default=0.01)
    r.add_argument("--prefiltre", default="ACCURATE")
    a = ap.parse_args()
    props = json.loads(Path(a.props).read_text())
    script = props.get("script", props)
    if a.cmd == "decouper":
        m, total = decouper(script, a.n)
        print(json.dumps(m))
        print(f"{total} images, {len(m)} morceaux de {min(x['fin'] - x['debut'] + 1 for x in m)} à "
              f"{max(x['fin'] - x['debut'] + 1 for x in m)} images", file=sys.stderr)
    else:
        reg = {"ech": a.ech or script.get("echantillons", 8), "res": a.res, "seuil": a.seuil, "rebonds": 6, "debruiteur": "oidn",
               "prefiltre": a.prefiltre, "visage": 1024}
        rendre(script, a.debut, a.fin, Path(a.dossier), reg)


if __name__ == "__main__":
    main()
