"""Timeline d'un script : portage de src/lib/timeline.ts (début et durée de chaque plan, mots). Sans bpy."""
FPS = 30


def timeline(script):
    plans, mots = [], []
    if script.get("mots"):
        i, curseur = 0, 0
        for p, plan in enumerate(script["plans"]):
            n = len(plan["texte"].split())
            tranche = script["mots"][i:i + n]
            i += n
            if p == len(script["plans"]) - 1:
                fin_s = max((tranche[-1]["fin"] if tranche else 0) + 0.6, script.get("dureeAudio", 0))
            else:
                fin_s = script["mots"][i]["debut"] if i < len(script["mots"]) else (tranche[-1]["fin"] if tranche else 0)
            fin = round(fin_s * FPS)
            plans.append({**plan, "debut": curseur, "duree": max(1, fin - curseur)})
            for m in tranche:
                mots.append({"mot": m["mot"], "debut": round(m["debut"] * FPS), "duree": max(1, round((m["fin"] - m["debut"]) * FPS))})
            curseur = fin
        return plans, mots
    curseur = 0
    for plan in script["plans"]:
        liste = plan["texte"].split()
        par_mot = round(0.36 * FPS)
        duree = max(round(1.8 * FPS), len(liste) * par_mot + 9)
        for k, m in enumerate(liste):
            mots.append({"mot": m, "debut": curseur + 4 + k * par_mot, "duree": par_mot})
        plans.append({**plan, "debut": curseur, "duree": duree})
        curseur += duree
    return plans, mots


def vues(plan):
    """Coupes dans un plan : "coupes": [{"a": 0.5, "camera", "personnages", "decor", "reglagesDecor", "objets", …}] = nouvelle image à 50 % de la réplique,
    même voix. Rend la liste des sous-plans (le premier = le plan lui-même), chacun avec ses propres debut et duree."""
    cs = plan.get("coupes") or []
    bornes = [0] + [round(c["a"] * plan["duree"]) for c in cs] + [plan["duree"]]
    base = {k: v for k, v in plan.items() if k != "coupes"}
    return [{**base, **({"objets": [], "reglagesDecor": {}, "personnages": []} if i else {}), **({k: v for k, v in cs[i - 1].items() if k != "a"} if i else {}),
             "debut": plan["debut"] + bornes[i], "duree": max(1, bornes[i + 1] - bornes[i])} for i in range(len(bornes) - 1)]
