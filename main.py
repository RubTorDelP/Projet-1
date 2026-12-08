#----------------------------------------------------------------------
#------------------------------Importation-----------------------------
#----------------------------------------------------------------------

import fltk
import pickle
import random
import time
import subprocess
import sys
import os


#----------------------------------------------------------------------
#------------------------------Constantes-------------------------------
#----------------------------------------------------------------------

TAILLE_ECRAN = (1600, 900)
RATIO = 16 / 9

LARG = TAILLE_ECRAN[0]
HAUT = LARG / RATIO

COULEUR_FOND = "#D3D3D3"

TAILLE_MIN = 3
TAILLE_MAX = 16

# 16 couleurs au maximum (une grille de n x n utilise n couleurs)
COULEURS_BASE = ["#FF0000", "#0000FF", "#FFFF00", "#00FF00", "#A020F0", "#FFA500", "#00FFFF", "#FF00FF", "#A52A2A", "#FFC0CB", "#008B8B", "#000080", "#006400", "#F0E68C", "#B03060", "#87CEFA"]
COULEURS_PROTANOPIE = ["#0072B2", "#E69F00", "#F0E442", "#56B4E9", "#000000", "#CC79A7", "#7A5195", "#332288", "#88CCEE", "#DDCC77", "#AA4499", "#44AA99", "#661100", "#6699CC", "#FFF2AE", "#1B3A4B"]
COULEURS_DEUTERANOPIE = ["#0072B2", "#E69F00", "#F0E442", "#56B4E9", "#000000", "#D55E00", "#7A5195", "#332288", "#88CCEE", "#DDCC77", "#AA4499", "#CC79A7", "#661100", "#6699CC", "#FFF2AE", "#1B3A4B"]
COULEURS_TRITANOPIE = ["#E41A1C", "#00A6A6", "#000000", "#FF7F7F", "#7F0000", "#B3E5E5", "#5E3C99", "#E7298A", "#006D6D", "#FDB4D8", "#3B0F4F", "#A6761D", "#4D0026", "#66C2A5", "#F4CAE4", "#2F4F4F"]


#----------------------------------------------------------------------
#------------------------------Variables globales-----------------------
#----------------------------------------------------------------------

echelle = 1
origine = (0, 0)
ecran = (0,0,0,0)

couleurs = COULEURS_BASE

# Paramètres transmis aux autres modes (voir sauvegarder_parametre)
taille = 5
plateau = [[(0, None) for col in range(taille)] for li in range(taille)]
vies_init = 3
nb_joueurs = 2
scores = [0] * 8
score_bot = 0
delai_bot = 1

survol = None               # rectangle (virtuel) survolé par la souris

#----------------------------------------------------------------------
#-----------------------------Redimensionnement-------------------------
#----------------------------------------------------------------------

def vers_ecran(x, y):
    ox, oy = origine
    return ox + x * echelle, oy + y * echelle


def vers_virtuel(x, y):
    ox, oy = origine
    return (x - ox) / echelle, (y - oy) / echelle


#----------------------------------------------------------------------
#--------------------------Fonctions de dessin--------------------------
#----------------------------------------------------------------------

def affiche_rectangle(x0, y0, x1, y1, couleur="black", remplissage="", epaisseur=1):
    """Dessine un rectangle donné en coordonnées virtuelles."""
    ax, ay = vers_ecran(x0, y0)
    bx, by = vers_ecran(x1, y1)
    fltk.rectangle(ax, ay, bx, by, couleur=couleur, remplissage=remplissage, epaisseur=max(1, epaisseur * echelle))


def affiche_cercle(x, y, r, remplissage):
    """Dessine un cercle donné en coordonnées virtuelles."""
    xe, ye = vers_ecran(x, y)
    fltk.cercle(xe, ye, max(1, r * echelle), couleur="black", remplissage=remplissage)


def affiche_image(x0, y0, x1, y1, fichier):

    ax, ay = vers_ecran(x0, y0)
    bx, by = vers_ecran(x1, y1)

    fltk.image((ax + bx) / 2, (ay + by) / 2, fichier, largeur=max(1, int(bx - ax)), hauteur=max(1, int(by - ay)), ancrage="center")


def affiche_texte(x, y, texte, taille, couleur="black", ancrage="nw"):

    xe, ye = vers_ecran(x, y)

    fltk.texte(xe, ye, texte, couleur=couleur, taille=max(1, int(taille * echelle)), ancrage=ancrage)


def affiche_grille(x0, y0, x1, y1, nombre, couleur="black"):

    cote = min(x1 - x0, y1 - y0)
    t = cote / nombre

    gx = x0 + (x1 - x0 - cote) / 2
    gy = y0 + (y1 - y0 - cote) / 2

    for i in range(nombre + 1):

        ax, ay = vers_ecran(gx + i * t, gy)
        bx, by = vers_ecran(gx + i * t, gy + cote)

        fltk.ligne(ax, ay, bx, by, couleur=couleur)

        ax, ay = vers_ecran(gx, gy + i * t)
        bx, by = vers_ecran(gx + cote, gy + i * t)

        fltk.ligne(ax, ay, bx, by, couleur=couleur)


#----------------------------------------------------------------------
#------------------------sauvegarder et charger-------------------------
#----------------------------------------------------------------------

def sauvegarde(cle, val):
    '''
    meme propriete que un dico mais non supprimer lors de la fin du programme
    entre : prend une cle et une donnée
    sortie: modifie le dico
    '''
    try:
        with open("data", "rb") as fichier:
            dico = pickle.load(fichier)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError):
        reset()
        with open("data", "rb") as fichier:
            dico = pickle.load(fichier)

    dico[cle] = val
    with open("data", "wb") as fichier:
        pickle.dump(dico, fichier)


def charge(cle):
    """
    meme propriete que un dico mais non supprimer lors de la fin du programme
    entre: prend une cle
    sortie: retourne la valeur de la cle (KeyError si elle n'existe pas)
    """
    try:
        with open("data", "rb") as fichier:
            dico = pickle.load(fichier)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError):
        dico = {}

    return dico[cle]


def charge_tout():
    """
    meme propriete que un dico mais non supprimer lors de la fin du programme
    sortie: le dico entier.
    """
    try:
        with open("data", "rb") as fichier:
            dico = pickle.load(fichier)
    except FileNotFoundError:
        # premier lancement : le fichier n'existe pas encore
        dico = {}
    except (EOFError, pickle.UnpicklingError):
        # fichier vide ou corrompu
        print("Attention : fichier 'data' illisible, on repart d'un dico vide.")
        dico = {}
    return dico


def reset():
    """
    meme propriete que un dico mais non supprimer lors de la fin du programme
    sortie: rend le dico vide
    """
    with open("data", "wb") as fichier:
        pickle.dump({}, fichier)


#----------------------------------------------------------------------
#--------------------------Connexion et Parametres---------------------
#----------------------------------------------------------------------
def deplacer_fenetre(x0, y0, x1, y1):
    """
    deplace et redimensionne la fenetre de fltk
    (x0, y0) : coin haut-gauche, (x1, y1) : coin bas-droit, en pixels
    """
    largeur = x1 - x0
    hauteur = y1 - y0
    if largeur <= 0 or hauteur <= 0:
        raise ValueError("x1 doit etre > x0 et y1 > y0")
    fenetre = getattr(fltk, "__canevas").root
    fenetre.geometry(f"{largeur}x{hauteur}+{x0}+{y0}")

def position_fenetre():
    """
    sortie: (x0, y0, x1, y1) la position actuelle de la fenetre de fltk
    """
    fenetre = getattr(fltk, "__canevas").root
    fenetre.update_idletasks()  # met a jour les dimensions reelles
    x0 = fenetre.winfo_x()
    y0 = fenetre.winfo_y()
    x1 = x0 + fenetre.winfo_width()
    y1 = y0 + fenetre.winfo_height()
    return (x0, y0, x1, y1)


def sauvegarder_parametre_defaut() :
    defaut = { "couleurs": "base", "ecran": None, "scores": [0] * 8, "score_bot": 0, "vies": 3, "nb_joueurs": 2, "delai_bot": 1.0, "plateau": None}
    sauvegarde("__parametres__",defaut)

def sauvegarder_parametre():
    """
    recupere tous les parametres du jeu, les place dans un dico et les enregistre dans data (cle "__parametres__")
    """
    global ecran
    
    # nom des couleurs utilisees
    if couleurs == COULEURS_PROTANOPIE:
        nom_couleurs = "protanopie"
    elif couleurs == COULEURS_DEUTERANOPIE:
        nom_couleurs = "deuteranopie"
    elif couleurs == COULEURS_TRITANOPIE:
        nom_couleurs = "tritanopie"
    else:
        nom_couleurs = "base"

    # position actuelle de la fenetre, si elle est ouverte
    try:
        ecran = position_fenetre()
    except AttributeError:
        ecran = None
    parametre = { "couleurs": nom_couleurs, "ecran": ecran, "scores": scores, "score_bot": score_bot, "vies": vies_init, "nb_joueurs": nb_joueurs, "delai_bot": delai_bot, "plateau": plateau, }
    
    sauvegarde("__parametres__", parametre)



def charger_parametre():
    """
    lit les parametres enregistres dans data (cle "__parametres__")
    et les remet dans les variables du jeu
    (valeurs par defaut pour ceux qui n'existent pas encore)
    """
    global couleurs, ecran, scores, score_bot, vies_init, nb_joueurs, delai_bot, plateau, taille

    try:
        parametre = charge("__parametres__")
    except KeyError:
        print("Erreur : aucun parametre enregistre dans data, valeurs par defaut")
        parametre = {}

    try:
        nom_couleurs = parametre["couleurs"]
    except KeyError:
        print("Erreur : parametre 'couleurs' absent, valeur par defaut")
        nom_couleurs = "base"

    try:
        ecran = parametre["ecran"]
        if ecran is None or ecran == (0,0,0,0):
            pass
        else:
            deplacer_fenetre(*ecran)
    except KeyError:
        print("Erreur : parametre 'ecran' absent, valeur par defaut")
        ecran = None

    try:
        scores = parametre["scores"]
    except KeyError:
        print("Erreur : parametre 'scores' absent, valeur par defaut")
        scores = [0] * 8

    try:
        score_bot = parametre["score_bot"]
    except KeyError:
        print("Erreur : parametre 'score_bot' absent, valeur par defaut")
        score_bot = 0

    try:
        vies_init = parametre["vies"]
    except KeyError:
        print("Erreur : parametre 'vies' absent, valeur par defaut")
        vies_init = 3

    try:
        nb_joueurs = parametre["nb_joueurs"]
    except KeyError:
        print("Erreur : parametre 'nb_joueurs' absent, valeur par defaut")
        nb_joueurs = 2

    try:
        delai_bot = parametre["delai_bot"]
    except KeyError:
        print("Erreur : parametre 'delai_bot' absent, valeur par defaut")
        delai_bot = 1

    try:
        if parametre["plateau"] is not None:
            plateau = parametre["plateau"]
            taille = len(plateau)
    except KeyError:
        print("Erreur : parametre 'plateau' absent, plateau inchange")

    if nom_couleurs == "protanopie":
        couleurs = COULEURS_PROTANOPIE
    elif nom_couleurs == "deuteranopie":
        couleurs = COULEURS_DEUTERANOPIE
    elif nom_couleurs == "tritanopie":
        couleurs = COULEURS_TRITANOPIE
    else:
        couleurs = COULEURS_BASE

def lancer(fichier):
    """
    lance le programme fichier (ex : "editeur.py") qui est dans le meme dossier
    """
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), fichier)
    subprocess.Popen([sys.executable, chemin])


#----------------------------------------------------------------------
#--------------------------------Menu-----------------------------------
#----------------------------------------------------------------------

# Zones du menu (coordonnées virtuelles, fenêtre de 1600 x 900)


zone_palette = (1310, 50, 1550, 290)            # aperçu 3 x 3 de la palette
bouton_base = (650, 300, 950, 400)          # lance base.py
bouton_bot_generateur = (650, 425, 950, 525)  # lance bot_generateur.py
bouton_bot_chercheur = (650, 550, 950, 650)   # lance bot_chercheur.py
bouton_couleurs = (1150, 780, 1550, 860)       # change de palette


def nom_palette():
    """Nom de la palette utilisée."""
    if couleurs == COULEURS_PROTANOPIE:
        return "protanopie"
    elif couleurs == COULEURS_DEUTERANOPIE:
        return "deuteranopie"
    elif couleurs == COULEURS_TRITANOPIE:
        return "tritanopie"
    return "base"


def palette_suivante():
    """base -> protanopie -> deuteranopie -> tritanopie -> base"""
    global couleurs
    if couleurs == COULEURS_BASE:
        couleurs = COULEURS_PROTANOPIE
    elif couleurs == COULEURS_PROTANOPIE:
        couleurs = COULEURS_DEUTERANOPIE
    elif couleurs == COULEURS_DEUTERANOPIE:
        couleurs = COULEURS_TRITANOPIE
    else:
        couleurs = COULEURS_BASE


def dans(x, y, rect):
    """True si le point (x, y) est dans le rectangle rect."""
    return rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]


def dessine_bouton(rect, texte, taille_texte):
    """Bouton : rectangle blanc, cadre noir épais s'il est survolé."""
    affiche_rectangle(*rect, remplissage="white", epaisseur=3 if survol == rect else 1)
    affiche_texte((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2, texte, taille_texte, ancrage="center")


def dessine_menu():
    fltk.efface_tout()
    fltk.rectangle(0, 0, fltk.largeur_fenetre(), fltk.hauteur_fenetre(), couleur=COULEUR_FOND, remplissage=COULEUR_FOND)

    # aperçu des 9 premières couleurs de la palette
    x0, y0, x1, y1 = zone_palette
    t = (x1 - x0) / 3
    for i in range(9):
        li, col = i // 3, i % 3
        affiche_rectangle(x0 + col * t, y0 + li * t, x0 + (col + 1) * t, y0 + (li + 1) * t, remplissage=couleurs[i])

    dessine_bouton(bouton_base, "Base", 36)
    dessine_bouton(bouton_bot_generateur, "Bot generateur", 22)
    dessine_bouton(bouton_bot_chercheur, "Bot chercheur", 22)
    dessine_bouton(bouton_couleurs, "Couleurs : " + nom_palette(), 22)
    fltk.mise_a_jour()


#----------------------------------------------------------------------
#------------------------------Main-------------------------------------
#----------------------------------------------------------------------

if __name__ == "__main__":

    fltk.cree_fenetre(TAILLE_ECRAN[0], TAILLE_ECRAN[1], redimension=True)

    charger_parametre()

    dessine_menu()

    while True:

        ev = fltk.attend_ev()
        typeEv = fltk.type_ev(ev)

        if typeEv == "Quitte":
            sauvegarder_parametre_defaut()
            break

        elif typeEv == "Redimension":
            echelle = min(fltk.largeur_fenetre() / LARG, fltk.hauteur_fenetre() / HAUT)
            origine = ((fltk.largeur_fenetre() - LARG * echelle) / 2, (fltk.hauteur_fenetre() - HAUT * echelle) / 2)

        elif typeEv == "ClicGauche":
            x, y = vers_virtuel(fltk.abscisse(ev), fltk.ordonnee(ev))
            if dans(x, y, bouton_base):
                sauvegarder_parametre()
                lancer("base.py")
                time.sleep(0.5)
                break
            elif dans(x, y, bouton_bot_generateur):
                sauvegarder_parametre()
                lancer("bot_generateur.py")
                time.sleep(0.5)
                break
            elif dans(x, y, bouton_bot_chercheur):
                sauvegarder_parametre()
                lancer("bot_solveur.py")
                time.sleep(0.5)
                break
            elif dans(x, y, bouton_couleurs):
                palette_suivante()
                sauvegarder_parametre()

        dessine_menu()

    fltk.ferme_fenetre()
