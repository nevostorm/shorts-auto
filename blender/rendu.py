"""Réglages communs de rendu Cycles (CPU, sans GPU sur GitHub Actions)."""
import math
import bpy
from mathutils import Euler, Vector

import geo


def nouvelle_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # les caches de matières et d'images pointent vers les données effacées : on les vide
    geo._mats.clear()
    import sys
    if "briques" in sys.modules:
        sys.modules["briques"]._speciales.clear()
        sys.modules["briques"]._images.clear()
    return bpy.context.scene


def reglages(scene, largeur, hauteur, echantillons=32, transparent=False):
    r = scene.render
    r.engine = "CYCLES"
    r.resolution_x = largeur
    r.resolution_y = hauteur
    r.resolution_percentage = 100
    r.film_transparent = transparent
    r.use_persistent_data = True
    c = scene.cycles
    c.device = "CPU"
    c.samples = echantillons
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.01
    c.use_denoising = True
    c.max_bounces = 6
    c.diffuse_bounces = 3
    c.glossy_bounces = 2
    c.transparent_max_bounces = 32  # halos des lampes superposés (océan)
    c.caustics_reflective = False
    c.caustics_refractive = False
    # couleurs fidèles au style actuel (blancs blancs, teintes saturées) ; AgX grisait les visages
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.look = "None"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA" if transparent else "RGB"


def eclairage_studio(scene, direction_three=(4, 8, 12), force_soleil=4.5, ciel="#e6eef5", force_ciel=1.3):
    """Lumière neutre pour les planches : ciel uniforme + soleil (équivalent hemisphere + directional)."""
    w = bpy.data.worlds.new("studio")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*geo.lineaire(ciel), 1)
    bg.inputs["Strength"].default_value = force_ciel
    l = bpy.data.lights.new("soleil", "SUN")
    l.energy = force_soleil
    l.angle = math.radians(4)
    ob = bpy.data.objects.new("soleil", l)
    scene.collection.objects.link(ob)
    d = (geo.CONV @ Vector((*direction_three, 0))).to_3d()
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


def camera(scene, position_three, cible_three, fov=None, ortho=None, nom="camera"):
    c = bpy.data.cameras.new(nom)
    ob = bpy.data.objects.new(nom, c)
    scene.collection.objects.link(ob)
    scene.camera = ob
    pos = (geo.CONV @ Vector((*position_three, 1))).to_3d()
    cib = (geo.CONV @ Vector((*cible_three, 1))).to_3d()
    ob.location = pos
    ob.rotation_euler = (cib - pos).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        c.type = "ORTHO"
        c.ortho_scale = ortho
    elif fov:
        # fov three.js = angle vertical ; Blender : capteur ajusté sur la hauteur
        c.sensor_fit = "VERTICAL"
        c.angle_y = math.radians(fov)
    c.clip_start = 0.1
    c.clip_end = 400
    return ob
