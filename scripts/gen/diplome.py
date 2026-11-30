"""Génère scripts/diplome-sport.json (vidéo 3) — mise en scène plan par plan."""
import json
P = {
 "heros": {"peau":"#eab892","haut":"#348ed7","typeHaut":"sweat","bas":"#23283c","cheveux":"#5a3a22","coiffure":"boucles","accessoires":["lunettes"]},
 "hugo": {"peau":"#f6d2b8","haut":"#e74c3c","typeHaut":"tshirt","bas":"#2c3e50","cheveux":"#e2c27a","coiffure":"boucles"},
 "coach": {"peau":"#b97a56","haut":"#d32a2a","typeHaut":"sweat","bas":"#d32a2a","cheveux":"#1a1a1a","coiffure":"courte","accessoires":["casquette","sifflet"]},
 "kevin": {"peau":"#eab892","haut":"#27ae60","typeHaut":"tshirt","bas":"#1b5e20","cheveux":"#e2c27a","coiffure":"courte","taille":1.1},
 "directeur": {"peau":"#eab892","haut":"#4a4f5c","typeHaut":"costume","bas":"#4a4f5c","cheveux":"#bdbdbd","coiffure":"courte","accessoires":["moustache","lunettes"]},
}
V = {
 "narrateur":{"modele":"fr_FR-tom-medium","vitesse":1.05},
 "heros":{"modele":"fr_FR-tom-medium","vitesse":1.0},
 "coach":{"modele":"fr_FR-upmc-medium","locuteur":1},
 "kevin":{"modele":"fr_FR-tom-medium","hauteur":2},
 "directeur":{"modele":"fr_FR-tom-medium","vitesse":1.12,"hauteur":-4},
}
def c(id, **k): d={"id":id}; d.update(k); return d
S=[]
def plan(texte, decor, cadrage, pers=None, **k):
    d={"texte":texte,"decor":decor,"cadrage":cadrage,"personnages":pers or []}; d.update(k); S.append(d)
def partie(eh="determine", ek="neutre", kh={}, kk={}):
    return dict(pers=[c("heros",position=[-1.9,0,0.2],regardeVers="kevin",expression=eh,**kh), c("kevin",position=[1.9,0,-0.2],regardeVers="heros",expression=ek,**kk)],
                objets=[{"type":"table","position":[0,0,0]},{"type":"echiquier","position":[0,1.97,0],"taille":0.9,"rotationY":90}])

# ACTE 1
plan("Dans mon monde, il n'y a pas d'examen écrit.","cour","decor",[c("heros",position=[0,0,3],expression="neutre")], mouvement="monte")
plan("Pour avoir ton diplôme, tu dois gagner une épreuve de sport.","stade","decor",[c("heros",position=[0,0,5],expression="surpris")], mouvement="monte", pauseApres=0.3)
plan("Hugo a choisi le foot.","stade","large",[c("hugo",position=[-3,0,-3],expression="determine",deplacement={"vers":[2,0,-3],"anim":"court"})], objets=[{"type":"ballon","position":[3,0.45,-2.6]}])
plan("Trois buts. Diplômé.","stade","gros-plan",[c("hugo",position=[0,0,-3],anim="victoire",tient="diplome",expression="rire")], texteEcran="DIPLÔMÉ", sons=[{"son":"vrai","volume":0.35}], pauseApres=0.4)
plan("Moi, mon sport préféré, c'est la lecture.","bibliotheque","moyen",[c("heros",anim="lit",tient="livre",expression="content")], mouvement="avant")
plan("La lecture, c'est pas un sport !","gymnase","gros-plan",[c("coach",anim="pointe",expression="furieux")], parlant="coach", mouvement="choc", sons=[{"son":"faux","volume":0.3}], pauseApres=0.4)
# ACTE 2
plan("Alors j'ai essayé.","gymnase","large",[c("heros",anim="mains-hanches",expression="determine")], mouvement="avant")
plan("Le foot.","stade","moyen",[c("heros",position=[0,0,-3],expression="determine",anim="court")], objets=[{"type":"ballon","position":[1.2,0.45,-1.8]}], texteEcran="LE FOOT")
plan("J'ai pris le ballon… dans la figure.","stade","moyen",[c("heros",position=[0,0,-3],anim="tombe",expression="ko",rotationY=180)],
     objets=[{"type":"ballon","position":[1.4,0.45,-1.6]}], mouvement="secousse", sons=[{"son":"boing","a":0.35,"volume":0.45}], pauseApres=0.5)
plan("Le basket.","gymnase","dos",[c("heros",position=[0,0,-2],rotationY=180,anim="lance",tient="basket",expression="determine")], texteEcran="LE BASKET")
plan("J'ai marqué. Dans le mauvais panier.","gymnase","moyen",
     [c("heros",position=[-1.6,0,0],anim="victoire",expression="rire",reaction={"a":0.5,"expression":"gene","anim":"idle"}), c("coach",position=[1.8,0,-0.8],regardeVers="heros",expression="choque",reaction={"a":0.5,"expression":"furieux","anim":"mains-hanches"})],
     sons=[{"son":"boing","a":0.55,"volume":0.4}], pauseApres=0.4)
plan("La course.","stade","profil",[c("heros",position=[-2,0,5.6],rotationY=90,expression="determine",deplacement={"vers":[1.5,0,5.6],"anim":"court","fin":0.9})], texteEcran="LA COURSE")
plan("Trois mètres.","stade","gros-plan",[c("heros",position=[0,0,5.6],anim="essouffle",expression="etourdi")], texteEcran="3 MÈTRES", sons=[{"son":"boing","volume":0.4}], pauseApres=0.6)
plan("Il te reste une semaine. Sinon, tu redoubles.","stade","contre-plongee",[c("coach",position=[0,0,4],anim="pointe",expression="colere")], parlant="coach", pauseApres=0.3)
plan("Une semaine. Pas assez pour devenir sportif.","chambre-nuit","moyen",[c("heros",position=[0,0,1],anim="assis",expression="triste")], mouvement="avant")
plan("Mais largement assez pour lire le règlement.","chambre-nuit","gros-plan",[c("heros",position=[0,0,1],anim="lit",tient="reglement",expression="malicieux")], mouvement="avant", pauseApres=0.3)
plan("Page quatre cent douze. Article douze.","chambre-nuit","objet",[], objets=[{"type":"reglement","position":[0,0.25,1.5],"rotationY":20}], mouvement="orbite", texteEcran="ARTICLE 12")
plan("Tout sport reconnu officiellement est accepté.","chambre-nuit","gros-plan",[c("heros",position=[0,0,1],anim="lit",tient="reglement",expression="determine")], parlant="heros")
plan("Et devine quel sport est reconnu officiellement…","chambre-nuit","tres-gros-plan",[c("heros",position=[0,0,1],expression="malicieux")], mouvement="avant", pauseApres=0.4)
plan("Les échecs.","gymnase","objet",[], objets=[{"type":"echiquier","position":[0,0.08,1]}], mouvement="choc", texteEcran="LES ÉCHECS", sons=[{"son":"vrai","volume":0.4}], pauseApres=0.6)
# ACTE 3
plan("Le jour de l'examen, j'ai défié le champion de l'école, Kevin.","gymnase","moyen", mouvement="orbite", **partie("determine","fier",{},{"anim":"bras-croises"}))
plan("Les échecs ? C'est quoi, les échecs ?","gymnase","gros-plan",[c("kevin",anim="haussement",expression="confus")], parlant="kevin", pauseApres=0.3)
plan("Quatre coups.","gymnase","objet",[], objets=[{"type":"echiquier","position":[0,0.08,1]}], mouvement="orbite", texteEcran="4 COUPS", pauseApres=0.3)
plan("C'est échec et mat, Kevin.","gymnase","gros-plan",[c("heros",expression="fier",anim="bras-croises")], parlant="heros", mouvement="choc", sons=[{"son":"vrai","volume":0.4}], pauseApres=0.5)
plan("C'est un sport, ça ?!","gymnase","gros-plan",[c("kevin",expression="choque",anim="bras-leves")], parlant="kevin", mouvement="choc", pauseApres=0.4)
plan("Bravo, tu as ton diplôme !","gymnase","moyen",[c("coach",anim="victoire",expression="rire")], parlant="coach", texteEcran="DIPLÔMÉ !",
     sons=[{"son":"vrai","volume":0.45},{"son":"applaudissements","a":0.1,"volume":0.4}], pauseApres=0.8)
plan("Premier élève diplômé sans transpirer.","gymnase","gros-plan",[c("heros",anim="victoire",tient="diplome",expression="rire")], mouvement="orbite", pauseApres=0.4)
plan("L'année d'après, ils ont changé la règle.","cour","decor",[c("directeur",position=[0,0,1],expression="fier")], mouvement="monte")
plan("Pour avoir son diplôme, il faudra lire un vrai livre.","cour","contre-plongee",[c("directeur",position=[0,0,0],anim="pointe",expression="malicieux")], parlant="directeur", pauseApres=0.4)
plan("Tous les sportifs ont paniqué.","cour-foule","moyen",
     [c("kevin",position=[-1.7,0,1],anim="lit",tient="livre",expression="terrifie"), c("hugo",position=[1.7,0,1],anim="lit",tient="livre",expression="pleure")], mouvement="secousse", sons=[{"son":"faux","volume":0.35}], pauseApres=0.4)
plan("Moi, j'en avais déjà lu trois cents.","bibliotheque","plongee",[c("heros",anim="lit",tient="livre",expression="fier")], mouvement="monte", pauseApres=1.8)

json.dump({"titre":"Pour avoir mon diplôme, je dois gagner une épreuve de sport 🏆","personnages":P,"voix":V,"plans":S},open("scripts/diplome-sport.json","w"),ensure_ascii=False,indent=1)
print(len(S),"plans")
