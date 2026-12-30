"""Mots au-dessus des têtes (série « Passant ») : métier en blanc (habitants), pseudo doré (joueurs). Toujours face à la caméra.
Tenue : "mot": "Forgeron" (+ "motJoueur": True = doré ; "motHaut": décalage vertical) ; dans un plan, le champ "mot" du personnage remplace celui de la tenue ("" = aucun) et "motHaut" aussi (deux mots qui se croisent).
Décor : d.mots = [(texte, (x, y, z), doré)]. La taille grandit un peu avec la distance pour rester lisible sur un téléphone."""
import bpy

import geo
import briques as B

PX = 150


def _image(texte, dore):
    nom = f"mot-{texte}-{dore}"
    import skia
    f = skia.Font(skia.Typeface.MakeFromFile(str(B.POLICES / "Poppins-Black.ttf")), PX * 0.7)
    w, h = int(f.measureText(texte) + PX * 0.5), PX
    if nom in B._images:
        return B._images[nom], w / h
    surf = skia.Surface(w, h)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 0))
    x, y = PX * 0.25, PX * 0.73
    enc = lambda col, **k: skia.Paint(AntiAlias=True, Color=skia.Color4f(*B._hex(col), 1), **k)
    c.drawString(texte, x, y, f, enc("#1d1426", Style=skia.Paint.kStroke_Style, StrokeWidth=PX * 0.15, StrokeJoin=skia.Paint.kRound_Join))
    c.drawString(texte, x, y, f, enc("#ffcf3f" if dore else "#ffffff"))
    im = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(float) / 255
    return B.image_bpy(nom, im), w / h


def _matiere(nom, image):
    if ("mot", nom) in B._speciales:
        return B._speciales[("mot", nom)]
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "OBJECT", "opacite"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(tex.outputs["Alpha"], mul.inputs[0])
    nt.links.new(at.outputs["Fac"], mul.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    B._speciales[("mot", nom)] = m
    return m


class Mots:
    def __init__(self, r):
        self.r = r
        self.liste = []                                     # (objet, fonction image -> (position three, opacité))
        for p in r.plan["personnages"]:
            q = r.persos[p["id"]]
            t = p.get("mot", q.tenue.get("mot"))
            if t:
                self._ajouter(t, q.tenue.get("motJoueur"), lambda q=q, p=p: (self._tete(q, p.get("motHaut")), 0 if q.corps.hide_render else self._opacite(q, p)))
        for q in (r.decor.foule.persos if r.decor.foule else []):
            if q.tenue.get("mot"):
                self._ajouter(q.tenue["mot"], q.tenue.get("motJoueur"), lambda q=q: (self._tete(q), 1))
        for t, pos, dore in getattr(r.decor, "mots", []):
            self._ajouter(t, dore, lambda pos=pos: (pos, 1))

    @staticmethod
    def _opacite(q, p):
        if "motOpacite" in p:
            return p["motOpacite"]
        return min(1, 0.25 + 0.95 * (1 - q.corps["transparence"]))        # le mot reste lisible plus longtemps que le corps

    @staticmethod
    def _tete(q, haut=None):
        m = geo.CONV_INV @ q.arm.matrix_world @ q.pose_mat["Head"] @ q.os_rest["Head"].inverted() @ geo.CONV
        e = q.tenue.get("taille", 1) or 1
        x, y, z = (m @ geo.T(0, 4.72, 0)).translation
        return x, y + 1.15 * e + 0.42 + (q.tenue.get("motHaut", 0) if haut is None else haut), z

    def _ajouter(self, texte, dore, etat):
        image, ratio = _image(texte, bool(dore))
        me = bpy.data.meshes.new("mot")
        me.from_pydata([(-ratio / 2, -0.5, 0), (ratio / 2, -0.5, 0), (ratio / 2, 0.5, 0), (-ratio / 2, 0.5, 0)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        me.materials.append(_matiere(image.name, image))
        ob = bpy.data.objects.new("mot", me)
        self.r.scene.collection.objects.link(ob)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        self.liste.append((ob, etat))

    def poser(self, f):
        cam = self.r.cam
        rot = cam.rotation_euler.to_matrix().to_4x4()
        for ob, etat in self.liste:
            pos, opacite = etat()
            loc = (geo.CONV @ geo.Vector((*pos, 1))).to_3d()
            d = (loc - cam.location).length
            e = self.r.plan.get("tailleMots", 1) * max(0.72, 0.034 * d)
            k = 1 - min(5.0, 0.3 * d) / d                    # un peu avancé vers la caméra (même taille à l'image) : un toit ne le cache pas
            loc, e = cam.location + (loc - cam.location) * k, e * k
            ob["opacite"] = float(opacite)
            ob.update_tag()
            ob.hide_render = opacite <= 0.003
            ob.matrix_world = geo.Matrix.Translation(loc) @ rot @ geo.S(e)
