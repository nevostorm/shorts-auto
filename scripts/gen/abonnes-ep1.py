"""Génère scripts/abonnes-ep1.json — série « Les abonnés décident de ma vie », épisode 1."""
import json
# Le héros garde TOUTE la série la coupe au bol et le pull choisis par sa mère (sauf si un vote les change).
P = {
 "heros": {"peau":"#eab892","haut":"#f2a7c3","typeHaut":"sweat","bas":"#7a6a3a","cheveux":"#5a3a22","coiffure":"bol"},
 "mere": {"peau":"#eab892","haut":"#e67e22","typeHaut":"chemise","bas":"#34495e","cheveux":"#5a3a22","coiffure":"chignon","accessoires":["lunettes"]},
 "cousine": {"peau":"#f0c9a8","haut":"#ff9ecf","typeHaut":"tshirt","bas":"#ff9ecf","cheveux":"#e2c27a","coiffure":"chignon","taille":0.72},
 "lina": {"peau":"#c68863","haut":"#2c3e50","typeHaut":"sweat","bas":"#1f1f2a","cheveux":"#1a1a1a","coiffure":"longue"},
 "kevin": {"peau":"#f0c9a8","haut":"#2ecc71","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#3b2a1a","coiffure":"courte","accessoires":["casquette"]},
 "prof": {"peau":"#d9a27c","haut":"#7f8c8d","typeHaut":"chemise","bas":"#34495e","cheveux":"#3b3b3b","coiffure":"courte","accessoires":["lunettes"]},
}
V = {
 "narrateur":{"modele":"fr_FR-tom-medium","vitesse":1.05},
 "mere":{"modele":"fr_FR-upmc-medium","locuteur":0},
 "lina":{"modele":"fr_FR-siwis-medium","vitesse":1.0,"hauteur":-1},
 "prof":{"modele":"fr_FR-upmc-medium","locuteur":1,"vitesse":1.1},
}
def c(id, **k): d={"id":id}; d.update(k); return d
S=[]
def plan(texte, decor, cadrage, pers=None, **k):
    d={"texte":texte,"decor":decor,"cadrage":cadrage,"personnages":pers or []}; d.update(k); S.append(d)
classe2 = lambda el="neutre", ek="malicieux": [
    c("lina",position=[-2.2,0,5.0],expression=el,anim="bras-croises"),
    c("kevin",position=[2.2,0,5.0],expression=ek,anim="mains-hanches")]

# ACTE 1 — la règle (ouverture : plan différent des autres vidéos + titre lisible)
plan("Dans mon monde, chacun a des abonnés. Et ce sont eux qui décident de sa vie.","rue-jour","large",[c("heros",position=[0,0,1],anim="bras-croises",expression="determine")], texteEcran="PARTIE 1", mouvement="avant")
plan("À chaque grand choix, ils votent. La majorité gagne. Toujours.","place","large",[c("heros",position=[0,0,3],anim="haussement",expression="neutre")], mouvement="arriere")
plan("Et si personne ne vote… c'est ma mère qui choisit.","salon","moyen",[c("heros",position=[-1.6,0,0.5],regardeVers="mere",expression="peur"), c("mere",position=[1.6,0,0],regardeVers="heros",expression="content")], sons=[{"son":"roulement","volume":0.3}])
plan("Coucou mon chéri !","salon","gros-plan",[c("mere",anim="salut",expression="content")], parlant="mere", pauseApres=0.3)
plan("Ma mère choisit toujours le pire.","salon","gros-plan",[c("heros",expression="gene")], mouvement="choc", sons=[{"son":"faux","volume":0.3}])
plan("Le problème, c'est que jusqu'à aujourd'hui, j'avais zéro abonné.","chambre","moyen",[c("heros",position=[0,0,1],anim="telephone",tient="telephone",expression="triste")], texteEcran="0 ABONNÉ")
plan("Alors c'est ma mère qui a choisi ma coupe de cheveux.","chambre","gros-plan",[c("heros",position=[0,0,1],expression="degout")], mouvement="avant")
plan("Mes vêtements.","chambre","moyen",[c("heros",position=[0,0,1],anim="haussement",expression="gene")], mouvement="monte", pauseApres=0.3)
plan("Et mon sport : la danse classique, avec ma petite cousine.","gymnase","moyen",[c("heros",position=[-2.2,0,0.5],anim="danse",expression="gene"), c("cousine",position=[2.0,0,0.5],anim="danse",expression="rire")], pauseApres=0.4)
# ACTE 2 — premier vote
plan("Mais aujourd'hui, j'ai enfin des abonnés. Vous.","rue-jour","gros-plan",[c("heros",position=[0,0,1],anim="pointe",expression="malicieux")], mouvement="avant")
plan("Et j'ai un premier choix à faire.","classe","large",[c("heros",position=[1.0,0,5.4],expression="determine")], texteDecor="Bienvenue Lina")
plan("Ce matin, il y a une nouvelle dans ma classe. Elle s'appelle Lina.","classe","moyen",[c("lina",position=[0,0,3.4],expression="neutre",anim="bras-croises")], cible="lina", texteDecor="Bienvenue Lina")
plan("Il reste deux places. À côté de Lina… ou à côté de Kevin.","classe","gros-plan",[c("prof",position=[0,0,-3.6],anim="pointe",expression="neutre")], parlant="prof", texteDecor="Bienvenue Lina", pauseApres=0.3)
plan("Lina, personne ne la connaît. Elle n'a dit qu'une phrase depuis ce matin.","classe","gros-plan",[c("lina",position=[0,0,3.4],expression="neutre")], cible="lina")
plan("Ne t'assieds pas à côté de moi.","classe","tres-gros-plan",[c("lina",position=[0,0,3.4],expression="colere")], cible="lina", parlant="lina", mouvement="avant", pauseApres=0.5)
plan("Kevin, c'est le plus populaire du collège. Mais il copie sur tout le monde. Et il se fait toujours prendre.","classe","moyen",[c("kevin",position=[0,0,3.4],anim="moque",expression="malicieux")], cible="kevin", mouvement="orbite")
plan("Alors, je m'assieds où ?","classe","large",[], texteDecor="A : Lina   B : Kevin", pauseApres=0.4)
plan("Écrivez A ou B en commentaire. Abonnez-vous pour voir la suite.","classe","moyen",classe2("neutre","content"), texteDecor="A : Lina   B : Kevin", texteEcran="A OU B ?", pauseApres=0.3)
plan("Et si vous ne votez pas…","salon","large",[c("mere",position=[0,0,0.5],expression="neutre")], mouvement="avant", sons=[{"son":"roulement","volume":0.35}])
plan("J'ai déjà une idée.","salon","large",[c("mere",position=[0,0,0.5],anim="mains-hanches",expression="malicieux")], parlant="mere", texteEcran="ABONNE-TOI", mouvement="avant", pauseApres=1.5)

json.dump({"titre":"Dans mon monde, ce sont les abonnés qui décident de ma vie — Partie 1","personnages":P,"voix":V,"plans":S},open("scripts/abonnes-ep1.json","w"),ensure_ascii=False,indent=1)
print(len(S),"plans")
