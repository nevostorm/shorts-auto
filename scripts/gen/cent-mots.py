"""Génère scripts/cent-mots.json (vidéo 4) — mise en scène plan par plan."""
import json
P = {
 "heros": {"peau":"#eab892","haut":"#348ed7","typeHaut":"sweat","bas":"#23283c","cheveux":"#5a3a22","coiffure":"boucles"},
 "sarah": {"peau":"#f0c9a8","haut":"#9b59b6","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#a0442b","coiffure":"longue"},
 "pere": {"peau":"#eab892","haut":"#3f9a5a","typeHaut":"chemise","bas":"#3b3b3b","cheveux":"#4a2f1d","coiffure":"courte","accessoires":["moustache"]},
 "prof": {"peau":"#d9a27c","haut":"#7f8c8d","typeHaut":"chemise","bas":"#34495e","cheveux":"#3b3b3b","coiffure":"courte","accessoires":["lunettes"]},
 "hugo": {"peau":"#f6d2b8","haut":"#e74c3c","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#e2c27a","coiffure":"boucles"},
 "cliente": {"peau":"#b97a56","haut":"#1abc9c","typeHaut":"chemise","bas":"#34495e","cheveux":"#1a1a1a","coiffure":"chignon"},
 "boulangere": {"peau":"#d9a27c","haut":"#fafafa","typeHaut":"chemise","bas":"#8a2d45","cheveux":"#7a4a26","coiffure":"chignon"},
}
V = {
 "narrateur":{"modele":"fr_FR-tom-medium","vitesse":1.05},
 "heros":{"modele":"fr_FR-tom-medium","vitesse":1.0},
 "sarah":{"modele":"fr_FR-siwis-medium","vitesse":1.03},
 "pere":{"modele":"fr_FR-upmc-medium","locuteur":1},
 "prof":{"modele":"fr_FR-upmc-medium","locuteur":1,"vitesse":1.1},
 "cliente":{"modele":"fr_FR-siwis-medium","hauteur":-1},
 "boulangere":{"modele":"fr_FR-upmc-medium","locuteur":0},
}
def c(id, **k): d={"id":id}; d.update(k); return d
S=[]
def plan(texte, decor, cadrage, pers=None, **k):
    d={"texte":texte,"decor":decor,"cadrage":cadrage,"personnages":pers or []}; d.update(k); S.append(d)
duo = lambda a,b,ea="neutre",eb="neutre",ka={},kb={}: [c(a,position=[-1.8,0,1],regardeVers=b,expression=ea,**ka), c(b,position=[1.8,0,-1],regardeVers=a,expression=eb,**kb)]
# le banc de la rue de nuit est en x = -7.6, z de -0.2 à 2.2, tourné vers +x
banc = lambda eh="amoureux", es="content", kh={}, ks={}: [
    c("heros",position=[-7.5,0.24,0.4],rotationY=90,anim="assis",expression=eh,**kh),
    c("sarah",position=[-7.5,0.24,1.7],rotationY=90,anim="assis",expression=es,**ks)]

# ACTE 1
plan("Dans mon monde, on n'a droit qu'à cent mots par jour.","place","decor",[c("heros",position=[0,0,3],expression="neutre")], mouvement="monte", texteEcran="100 MOTS")
plan("Après, plus un son. Jusqu'à minuit.","mairie-nuit","large",[], mouvement="avant", pauseApres=0.3)
plan("Alors ici, tout le monde parle peu.","boulangerie","trois-quarts",
     [c("cliente",position=[-1.6,0,-0.8],regardeVers="boulangere",expression="neutre"), c("boulangere",position=[1.4,0,-4.7],regardeVers="cliente",expression="neutre")])
plan("Baguette.","boulangerie","gros-plan",[c("cliente",anim="pointe",expression="determine")], parlant="cliente", pauseApres=0.3)
plan("Un euro.","boulangerie","gros-plan",[c("boulangere",position=[0,0,-4.7],anim="tend",tient="baguette",expression="neutre")], parlant="boulangere", pauseApres=0.4)
plan("Mes pensées, elles, sont gratuites. Heureusement.","rue-jour","gros-plan",[c("heros",expression="malicieux")], mouvement="orbite")
plan("Ce matin, j'avais un plan : garder tous mes mots pour ce soir.","chambre","moyen",[c("heros",position=[0,0,1],anim="mains-hanches",expression="determine")], texteEcran="100", mouvement="avant")
plan("Ce soir, je dis à Sarah que je l'aime.","chambre","gros-plan",[c("heros",position=[0,0,1],anim="tend",tient="bouquet",expression="amoureux")], pauseApres=0.4)
# ACTE 2
plan("Mais au petit-déjeuner, mon père a demandé :","salon","moyen",
     [c("heros",position=[-1.6,0,0.5],regardeVers="pere",expression="neutre"), c("pere",position=[1.6,0,0],regardeVers="heros",expression="content")])
plan("Bien dormi ?","salon","gros-plan",[c("pere",expression="content")], parlant="pere")
plan("Oui.","salon","gros-plan",[c("heros",expression="neutre")], parlant="heros", texteEcran="99", pauseApres=0.5)
plan("En classe, le prof m'a interrogé.","classe","large",[c("prof",position=[0,0,-3.6],expression="fier")], texteDecor="La photosynthèse")
plan("Explique-moi la photosynthèse.","classe","gros-plan",[c("prof",position=[0,0,-3.6],anim="pointe",expression="malicieux")], parlant="prof")
plan("Trente-deux mots.","classe","gros-plan",[c("heros",expression="gene",parle=True,anim="haussement")], texteEcran="67", mouvement="choc", sons=[{"son":"faux","volume":0.3}], pauseApres=0.4)
plan("À la cantine, Hugo m'a raconté une blague.","cantine","moyen",
     [c("heros",position=[-1.6,0,0.5],regardeVers="hugo",expression="content"), c("hugo",position=[1.6,0,0],regardeVers="heros",expression="rire",parle=True)])
plan('J\'ai éclaté de rire. Vingt-six "ha". Ça compte aussi.',"cantine","gros-plan",[c("heros",expression="rire",anim="saute")], prononciation="J'ai éclaté de rire. Vingt-six ha. Ça compte aussi.", texteEcran="41", pauseApres=0.4)
plan("Puis il y a eu le match de foot.","stade","large",[c("heros",position=[-3,0,-3],expression="determine",deplacement={"vers":[2,0,-3],"anim":"court"})], objets=[{"type":"ballon","position":[3,0.45,-2.6]}])
plan("Fais la passe ! Passe ! Passe !","stade","gros-plan",[c("heros",position=[0,0,-3],anim="bras-leves",expression="furieux")], parlant="heros", mouvement="secousse")
plan("Trente-huit fois.","stade","gros-plan",[c("heros",position=[0,0,-3],anim="essouffle",expression="etourdi")], texteEcran="3", sons=[{"son":"faux","volume":0.35}], pauseApres=0.5)
plan("Le soir, devant chez Sarah, il me restait… trois mots.","rue-nuit","dos",[c("heros",position=[0,0,8],expression="peur",deplacement={"vers":[0,0,2],"fin":0.85})], texteEcran="3 MOTS", pauseApres=0.4)
# ACTE 3
plan("Salut ! Ça va ?","rue-nuit","epaule",duo("heros","sarah","gene","content",{},{"anim":"salut"}), epauleDe="heros", cible="sarah", parlant="sarah")
plan("Je n'ai rien répondu. Chaque mot comptait.","rue-nuit","epaule",duo("heros","sarah","gene","content"), epauleDe="sarah", cible="heros", pauseApres=0.3)
plan("Tu ne dis rien ?","rue-nuit","gros-plan",[c("sarah",expression="confus")], parlant="sarah", pauseApres=0.4)
plan("J'ai pris une grande inspiration.","rue-nuit","tres-gros-plan",[c("heros",expression="determine")], mouvement="avant", sons=[{"son":"roulement","volume":0.35}])
plan("Je t'aime.","rue-nuit","gros-plan",[c("heros",expression="amoureux")], parlant="heros", texteEcran="0", mouvement="choc", pauseApres=0.4)
plan("Silence.","rue-nuit","moyen",duo("heros","sarah","gene","surpris"), mouvement="fixe", pauseApres=1.2)
plan("Moi aussi ! Je t'aime depuis la maternelle, depuis le jour où tu m'as prêté ta gomme, et quand tu ris, je…","rue-nuit","gros-plan",
     [c("sarah",expression="amoureux",reaction={"a":0.93,"expression":"choque"})], parlant="sarah", mouvement="avant")
plan("Plus un son. Elle aussi avait tout dépensé.","rue-nuit","gros-plan",[c("sarah",expression="gene")], texteEcran="0", sons=[{"son":"boing","a":0.2,"volume":0.35}], pauseApres=0.4)
plan("Alors on s'est assis sur un banc. Sans un mot. Jusqu'à minuit.","rue-nuit","large",banc(), cible="heros", zoom=1.3, mouvement="arriere", pauseApres=0.6)
plan("À minuit pile, j'avais de nouveau cent mots.","mairie-nuit","large",[], texteEcran="100", mouvement="avant", sons=[{"son":"vrai","volume":0.35}])
plan("Sarah, depuis le premier jour, je voulais te dire que…","rue-nuit","gros-plan",banc("amoureux","content")[:1], cible="heros", parlant="heros")
plan("Chut. Garde-les pour plus tard.","rue-nuit","large",banc("amoureux","malicieux",{},{}), cible="heros", zoom=1.3, parlant="sarah", mouvement="monte", pauseApres=2.0)

json.dump({"titre":"Dans mon monde, on n'a droit qu'à 100 mots par jour 🤐","personnages":P,"voix":V,"plans":S},open("scripts/cent-mots.json","w"),ensure_ascii=False,indent=1)
print(len(S),"plans")
