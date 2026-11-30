"""Génère scripts/super-pouvoir.json (vidéo 5) — mise en scène plan par plan."""
import json
P = {
 "heros": {"peau":"#eab892","haut":"#348ed7","typeHaut":"sweat","bas":"#23283c","cheveux":"#5a3a22","coiffure":"boucles"},
 "sarah": {"peau":"#f0c9a8","haut":"#9b59b6","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#a0442b","coiffure":"longue"},
 "hugo": {"peau":"#f6d2b8","haut":"#e74c3c","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#e2c27a","coiffure":"boucles"},
 "ines": {"peau":"#b97a56","haut":"#f39c12","typeHaut":"sweat","bas":"#34495e","cheveux":"#1a1a1a","coiffure":"chignon"},
 "kevin": {"peau":"#f0c9a8","haut":"#2ecc71","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#3b2a1a","coiffure":"courte","accessoires":["casquette"]},
 "maire": {"peau":"#e8b996","haut":"#2c3e50","typeHaut":"costume","bas":"#2c3e50","cheveux":"#9a9a9a","coiffure":"courte","accessoires":["echarpe-maire","moustache"]},
 "boulangere": {"peau":"#d9a27c","haut":"#fafafa","typeHaut":"chemise","bas":"#8a2d45","cheveux":"#7a4a26","coiffure":"chignon"},
}
V = {
 "narrateur":{"modele":"fr_FR-tom-medium","vitesse":1.05},
 "heros":{"modele":"fr_FR-tom-medium","vitesse":1.0},
 "sarah":{"modele":"fr_FR-siwis-medium","vitesse":1.03},
 "maire":{"modele":"fr_FR-upmc-medium","locuteur":1,"vitesse":1.05},
 "kevin":{"modele":"fr_FR-tom-medium","hauteur":2,"vitesse":0.95},
 "hugo":{"modele":"fr_FR-tom-medium","hauteur":1},
 "boulangere":{"modele":"fr_FR-upmc-medium","locuteur":0},
}
def c(id, **k): d={"id":id}; d.update(k); return d
S=[]
def plan(texte, decor, cadrage, pers=None, **k):
    d={"texte":texte,"decor":decor,"cadrage":cadrage,"personnages":pers or []}; d.update(k); S.append(d)
# chaussette droite : pointe vers +x ; gauche : retournée (rotationY 180)
DROITE = {"type":"chaussette","position":[0,1.2,2.2],"taille":1.6}
GAUCHE = {"type":"chaussette","position":[0,1.2,2.2],"taille":1.6,"rotationY":180}
ceremonie = lambda qui, eq="neutre", em="fier", kq={}: [
    c("maire",position=[1.6,0,0],regardeVers=qui,expression=em,tient="reglement"),
    c(qui,position=[-1.6,0,0.6],regardeVers="maire",expression=eq,**kq)]

# ACTE 1 — la règle
plan("Dans mon monde, le jour de nos quatorze ans, on reçoit un super-pouvoir.","place","decor",[c("heros",position=[0,0,3],expression="determine")], mouvement="monte", texteEcran="14 ANS")
plan("Un seul. Pour toute la vie.","place","large",ceremonie("hugo","determine"), mouvement="avant", pauseApres=0.3)
plan("Hugo, lui, a eu le droit de voler.","place","large",[c("hugo",position=[0,0,1],anim="bras-leves",expression="fier",deplacement={"vers":[0,2.5,1],"fin":0.9})], mouvement="monte", sons=[{"son":"whoosh","volume":0.4}])
plan("Inès peut soulever une table sans effort.","cantine","large",[c("ines",position=[0,0,0.5],anim="bras-leves",expression="fier")], objets=[{"type":"table","position":[0,5.6,0.5]}], mouvement="avant")
plan("Et puis, ça a été mon tour.","place","large",ceremonie("heros","peur"), mouvement="avant", sons=[{"son":"roulement","volume":0.35}], pauseApres=0.3)
plan("Ton pouvoir… faire apparaître une chaussette.","place","epaule",ceremonie("heros","surpris","gene",{"anim":"tend","tient":"chaussette"}), epauleDe="heros", cible="maire", parlant="maire", flash=True, pauseApres=0.4)
plan("Une chaussette. Une seule. Toujours la même : rayée rouge. Et toujours pour le pied droit.","place","objet",[], objets=[DROITE], cibleObjet=0, mouvement="orbite")
plan("Toute la salle a éclaté de rire.","place","large",ceremonie("heros","gene","rire",{"tient":"chaussette"}), mouvement="arriere", sons=[{"son":"boing","volume":0.3}], pauseApres=0.4)
# ACTE 2 — un pouvoir inutile
plan("Alors, je me suis entraîné.","chambre","moyen",[c("heros",position=[0,0,1],anim="tend",tient="chaussette",expression="determine")], flash=True)
plan("Une chaussette droite. Puis une autre chaussette droite. Puis une autre.","chambre","large",[c("heros",position=[0,0,1],anim="haussement",expression="gene")],
     objets=[{"type":"chaussette","position":[x,0.2,z],"rotationY":0} for x,z in [(-2,2),(-1.2,2.6),(1.4,2.3),(2.2,1.4),(-2.6,0.8),(0.6,3)]], mouvement="arriere")
plan("Au bout d'une semaine, j'en avais quatre cent douze.","chambre","large",[c("heros",position=[0,0,1],anim="tombe",expression="etourdi")],
     objets=[{"type":"chaussette","position":[(i%7)*0.9-2.7,0.2+(i//7)*0.25,2.6-(i%3)*0.6],"rotationY":(i*37)%40} for i in range(28)], texteEcran="412", mouvement="choc")
plan("Et pas une seule paire.","chambre","gros-plan",[c("heros",position=[0,0,1],expression="triste")], pauseApres=0.4)
plan("Au collège, j'avais un surnom.","cour","moyen",[c("heros",position=[-1.6,0,0.5],regardeVers="kevin",expression="gene"), c("kevin",position=[1.6,0,0],regardeVers="heros",expression="malicieux")])
plan("Hé ! Chaussette-Man !","cour","gros-plan",[c("kevin",anim="moque",expression="rire")], parlant="kevin", pauseApres=0.3)
plan("Hugo arrivait en volant. Moi, j'arrivais à pied.","cour","large",[c("hugo",position=[2,3,-1],anim="bras-leves",expression="content",deplacement={"vers":[-2,3,1]}), c("heros",position=[1,0,3],anim="marche",expression="triste",deplacement={"vers":[-1,0,3]})], mouvement="panoramique")
plan("À la boulangerie, j'ai voulu payer avec une chaussette.","boulangerie","trois-quarts",
     [c("heros",position=[-1.6,0,-0.8],regardeVers="boulangere",anim="tend",tient="chaussette",expression="content"), c("boulangere",position=[1.4,0,-4.7],regardeVers="heros",expression="confus")])
plan("Une seule ? Ça ne vaut rien. Il en faut deux.","boulangerie","gros-plan",[c("boulangere",position=[0,0,-4.7],anim="bras-croises",expression="degout")], parlant="boulangere", pauseApres=0.4)
# ACTE 3 — la paire
plan("Un mois plus tard, c'était au tour de Sarah. Quatorze ans.","place","large",ceremonie("sarah","peur"), mouvement="avant")
plan("Sarah, la fille la plus gentille du collège.","place","gros-plan",[c("sarah",position=[-1.6,0,0.6],expression="content")], cible="sarah", mouvement="orbite")
plan("Ton pouvoir… faire apparaître une chaussette.","place","epaule",ceremonie("sarah","surpris","gene",{"anim":"tend","tient":"chaussette"}), epauleDe="sarah", cible="maire", parlant="maire", flash=True, pauseApres=0.4)
plan("Toute la salle a encore éclaté de rire.","place","large",ceremonie("sarah","pleure","rire",{"tient":"chaussette"}), mouvement="arriere", pauseApres=0.3)
plan("Une chaussette… c'est nul.","place","gros-plan",[c("sarah",position=[-1.6,0,0.6],expression="triste",tient="chaussette")], cible="sarah", parlant="sarah", pauseApres=0.4)
plan("Mais moi, j'avais remarqué un détail.","place","tres-gros-plan",[c("heros",position=[0,0,3],expression="malicieux")], mouvement="avant", sons=[{"son":"roulement","volume":0.3}])
plan("Sa chaussette était rayée rouge. Comme la mienne. Mais pour le pied gauche.","place","objet",[], objets=[GAUCHE], cibleObjet=0, mouvement="orbite", pauseApres=0.3)
plan("Sarah, attends !","place","moyen",[c("heros",position=[-3,0,2],anim="court",expression="determine",deplacement={"vers":[-1.6,0,0.8],"anim":"court","fin":0.8}), c("sarah",position=[1.4,0,0.6],regardeVers="heros",expression="triste",tient="chaussette")], parlant="heros")
plan("J'ai fait apparaître la mienne.","place","objet",[],
     objets=[{"type":"chaussette","position":[-0.4,1.2,2.2],"taille":0.9,"rotationY":180},{"type":"chaussette","position":[0.4,1.2,2.2],"taille":0.9}], zoom=1.7, flash=True, sons=[{"son":"vrai","volume":0.35}])
plan("Pour la première fois, mon pouvoir servait à quelque chose : une paire.","place","moyen",[c("heros",position=[-1.6,0,0.8],regardeVers="sarah",tient="chaussette",expression="content"), c("sarah",position=[1.6,0,0.8],regardeVers="heros",tient="chaussette",expression="surpris")], mouvement="avant", texteEcran="1 PAIRE")
plan("Elles vont ensemble !","place","gros-plan",[c("sarah",position=[1.2,0,0.8],expression="surpris",reaction={"a":0.5,"expression":"amoureux"})], cible="sarah", parlant="sarah", pauseApres=0.4)
plan("Seuls, nos pouvoirs étaient nuls. Ensemble, on fait des paires.","place","moyen",[c("heros",position=[-1.2,0,0.8],regardeVers="sarah",expression="amoureux"), c("sarah",position=[1.2,0,0.8],regardeVers="heros",expression="amoureux")], mouvement="orbite", pauseApres=0.4)
plan("Il lui a fallu une semaine pour rattraper mes quatre cent douze chaussettes.","chambre","large",[c("sarah",position=[0,0,1],anim="essouffle",expression="etourdi")],
     objets=[{"type":"chaussette","position":[(i%7)*0.9-2.7,0.2+(i//7)*0.25,2.6-(i%3)*0.6],"rotationY":180 if i%2 else 0} for i in range(28)], texteEcran="412 PAIRES")
plan("Aujourd'hui, on a notre propre boutique de chaussettes.","boulangerie","large",[c("heros",position=[-1,0,-4.7],expression="fier"), c("sarah",position=[1,0,-4.7],expression="content")], texteDecor="LA PAIRE", mouvement="avant")
plan("Et devinez qui vient tous les matins ?","boulangerie","trois-quarts",[c("heros",position=[-1,0,-4.7],expression="malicieux"), c("hugo",position=[-1.6,0,-0.8],regardeVers="heros",expression="content")], pauseApres=0.3)
plan("Deux paires, s'il te plaît. Il fait froid, là-haut.","boulangerie","gros-plan",[c("hugo",position=[0,0,-0.8],anim="tend",expression="gene")], parlant="hugo", pauseApres=1.5)

json.dump({"titre":"Dans mon monde, on reçoit un super-pouvoir à 14 ans. Le mien est nul 🧦","personnages":P,"voix":V,"plans":S},open("scripts/super-pouvoir.json","w"),ensure_ascii=False,indent=1)
print(len(S),"plans")
