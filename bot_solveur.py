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





IMAGES = {1: "images/cat.png", 2: "images/mouse.png"}

# Correspondance entre les mots des commandes et les numéros des pièces
PIECES = {"vide": 0, "chat": 1, "souris": 2}
NOMS_PIECES = {0: "vide", 1: "un chat", 2: "une souris"}

# Jetons du mode jeu : nom dans les commandes -> couleur affichée
JETONS = {"vert": "green", "gris": "gray", "blanc": "white"}

# Zones de l'écran (coordonnées virtuelles, fenêtre de 1600 x 900)
zone_plateau = (100, 50, 900, 850)
zone_colonne = (980, 50, 1110, 440)        # colonne fixe de 3 cases
zone_grille_selec = (1110, 50, 1500, 440)  # grille carrée à côté
zone_info = (980, 460, 1500, 640)          # panneau d'informations (jeu)
zone_commande = (980, 720, 1500, 850)


#----------------------------------------------------------------------
#------------------------------Variables globales-----------------------
#----------------------------------------------------------------------

echelle = 1
origine = (0, 0)
ecran = (0,0,0,0)

taille = 5
tailles_jouables = taille * taille     # nombre de cases qui ne sont pas des trous (None)

# Chaque case contient (type_piece, couleur)
# 0 = vide, 1 = chat, 2 = souris ; None = trou (pas de carte)
plateau = [[(0, None) for col in range(taille)] for li in range(taille)]

mode = "editeur"            # "editeur" ou "jeu"

# --- Éditeur
outil = None                # None, "chat", "souris" ou "gomme"
couleur_choisie = None      # None ou une couleur de couleurs
historique = []             # copies du plateau pour le bouton Annuler

# --- Paramètres de partie
vies_init = 3
nb_joueurs = 2
joueur_defi = 0             # indice du joueur qui propose le défi
scores = [0] * 8

# --- Mode jeu
revele = []                 # revele[li][col] : True si la carte est retournée
jetons = []                 # jetons[li][col] : ensemble de noms de jetons
erreurs = set()             # cases retournées avec une mauvaise annonce
annonce = None              # None, "chat", "souris" ou "vide"
outil_jeton = None          # None, "vert", "gris", "blanc" ou "gomme"
vies = 0
defi_fini = False

# --- Souris
survol = None               # rectangle (virtuel) survolé par la souris

# --- Commande
commande = ""
commande_retour = "Tapez aide pour la liste des commandes"
commande_retour_couleur = "black"
# --- bot
score_bot = 0
delai_bot = 1
instantane = False          # True : le bot joue sans attendre (delai 0)
pause_bot = False           # True : le bot est en pause
commandes_bot = []          # coups du bot à jouer, un par un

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
#--------------------------Vérification des règles----------------------
#----------------------------------------------------------------------

def verif_plateau(plateau):
    """
    Vérifie toutes les règles de préparation d'un défi :
      - toutes les cases (sauf les trous None) ont une couleur ;
      - nombre de cartes = nombre de couleurs au carré ;
      - chaque couleur a un et un seul chat et une et une seule souris ;
      - pas deux chats (ni deux souris) sur une même ligne ou colonne ;
      - pas de chat et de souris de même couleur sur deux cases
        adjacentes, y compris en diagonale.
    entree : le plateau (liste de listes de (type_piece, couleur))
    sortie : la liste des messages d'erreur (vide si le plateau est valide)
    """
    n = len(plateau)
    liste_erreurs = []

    # 1. Cases sans couleur
    for li in range(n):
        for col in range(n):
            if plateau[li][col] is not None and plateau[li][col][0] != 0 and plateau[li][col][1] is None:
                liste_erreurs.append("Erreur : un chat ou une souris n'a pas de couleur")
                return liste_erreurs   # inutile d'aller plus loin

    # 2. Nombre de couleurs
    couleurs_utilisees = []
    nb_cartes = 0
    for li in range(n):
        for col in range(n):
            if plateau[li][col] is None or plateau[li][col] == (0, None):
                continue            # trou ou case blanche : pas de carte
            nb_cartes += 1
            couleur = plateau[li][col][1]
            if couleur not in couleurs_utilisees:
                couleurs_utilisees.append(couleur)

    if nb_cartes != len(couleurs_utilisees) ** 2:
        liste_erreurs.append("Erreur : " + str(nb_cartes) + " cartes pour " + str(len(couleurs_utilisees)) + " couleurs (il en faut " + str(len(couleurs_utilisees) ** 2) + ")")

    # 3. Un seul chat et une seule souris par couleur
    for couleur in couleurs_utilisees:
        for piece, nom in ((1, "chat"), (2, "souris")):
            nb = 0
            for li in range(n):
                for col in range(n):
                    if plateau[li][col] == (piece, couleur):
                        nb += 1
            if nb != 1:
                liste_erreurs.append("Erreur : la couleur " + couleur + " a " + str(nb) + " " + nom + ("s" if nb > 1 and piece == 1 else "") + (" (il en faut exactement un)" if piece == 1 else " (il en faut exactement une)"))

    # 4. Deux chats / deux souris sur une même ligne ou colonne
    for piece, nom in ((1, "chats"), (2, "souris")):
        for i in range(n):
            nb_ligne = sum(1 for col in range(n) if plateau[i][col] is not None and plateau[i][col][0] == piece)
            nb_colonne = sum(1 for li in range(n) if plateau[li][i] is not None and plateau[li][i][0] == piece)

            if nb_ligne > 1:
                liste_erreurs.append("Erreur : deux " + nom + " sur la même ligne (ligne " + str(i + 1) + ")")
            if nb_colonne > 1:
                liste_erreurs.append("Erreur : deux " + nom + " sur la même colonne (colonne " + str(i + 1) + ")")

    # 5. Chat et souris de même couleur adjacents
    for li in range(n):
        for col in range(n):
            if plateau[li][col] is None:
                continue
            piece, couleur = plateau[li][col]
            if piece != 1:
                continue
            for dl in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    l2, c2 = li + dl, col + dc
                    if (dl, dc) != (0, 0) and 0 <= l2 < n and 0 <= c2 < n:
                        if plateau[l2][c2] == (2, couleur):
                            liste_erreurs.append("Erreur : chat et souris " + couleur + " adjacents en (" + str(li + 1) + ", " + str(col + 1) + ") et (" + str(l2 + 1) + ", " + str(c2 + 1) + ")")

    return liste_erreurs


#----------------------------------------------------------------------
#----------------------------Géométrie----------------------------------
#----------------------------------------------------------------------

def case_de(x, y, x0, y0, x1, y1, nombre):

    cote = min(x1 - x0, y1 - y0)
    t = cote / nombre

    gx = x0 + (x1 - x0 - cote) / 2
    gy = y0 + (y1 - y0 - cote) / 2

    col = int((x - gx) // t)
    li = int((y - gy) // t)

    if 0 <= li < nombre and 0 <= col < nombre:
        return li, col

    return None


def coins_case(li, col, x0, y0, x1, y1, nombre):

    cote = min(x1 - x0, y1 - y0)
    t = cote / nombre

    gx = x0 + (x1 - x0 - cote) / 2
    gy = y0 + (y1 - y0 - cote) / 2

    return (gx + col * t, gy + li * t, gx + (col + 1) * t, gy + (li + 1) * t)


def dans(x, y, rect):
    """True si le point (x, y) est dans le rectangle rect."""
    x0, y0, x1, y1 = rect
    return x0 <= x <= x1 and y0 <= y <= y1


def case_colonne(i):
    """Rectangle de la i-ème case de la colonne fixe (0, 1 ou 2)."""
    x0, y0, x1, y1 = zone_colonne
    h = (y1 - y0) / 3
    return (x0, y0 + i * h, x1, y0 + (i + 1) * h)


def cote_grille_couleurs():
    """3 x 3 jusqu'à 9 couleurs, 4 x 4 au-delà."""
    return 3 if taille <= 9 else 4


#----------------------------------------------------------------------
#-----------------------Éléments cliquables------------------------------
#----------------------------------------------------------------------
# Chaque élément est un tuple (rectangle, commande, selectionne).
# Un clic sur l'élément exécute la commande texte : toutes les actions
# de la souris passent donc par execution_commande ("actions primaires").

def elements_selection():
    """Cases de la colonne fixe et de la grille carrée."""
    elements = []

    if mode == "editeur":
        for i, nom in enumerate(("chat", "souris", "gomme")):
            elements.append((case_colonne(i), "choisir " + nom, outil == nom))

        k = cote_grille_couleurs()
        nb = min(int(tailles_jouables ** 0.5), len(couleurs))
        for i in range(nb):
            rect = coins_case(i // k, i % k, *zone_grille_selec, k)
            elements.append((rect, "couleur " + couleurs[i], couleur_choisie == couleurs[i]))
        # Outil trou dans la première case libre de la grille des couleurs
        if nb < k * k:
            elements.append((coins_case(nb // k, nb % k, *zone_grille_selec, k), "choisir trou", outil == "trou"))
    else:
        for i, nom in enumerate(("chat", "souris", "vide")):
            elements.append((case_colonne(i), "choisir " + nom, annonce == nom))

        for i, nom in enumerate(("gomme", "vert", "gris", "blanc")):
            rect = coins_case(i // 2, i % 2, *zone_grille_selec, 2)
            elements.append((rect, "choisir " + nom, outil_jeton == nom))

    return elements


def boutons():
    """Liste des boutons (rectangle, texte, commande) selon le mode."""
    liste = []
    x0, x1 = zone_colonne[0], zone_grille_selec[2]

    if mode == "editeur":
        # Ligne 1 : Valider, Aide, Annuler, Effacer tout
        textes = [("Valider", "verifier"), ("Aide", "aide"), ("Annuler", "annuler"), ("Effacer tout", "effacer")]
        larg = (x1 - x0 - 3 * 10) / 4
        for i, (texte, cmd) in enumerate(textes):
            bx = x0 + i * (larg + 10)
            liste.append(((bx, 460, bx + larg, 510), texte, cmd))

        # Ligne 2 : + / - pour la taille, les vies et les joueurs, puis Jeu
        reglages = [("nouvelle", taille), ("vies", vies_init), ("joueurs", nb_joueurs)]
        for i, (cmd, val) in enumerate(reglages):
            bx = x0 + i * 125
            liste.append(((bx, 555, bx + 50, 595), "+", cmd + " " + str(val + 1)))
            liste.append(((bx + 55, 555, bx + 105, 595), "-", cmd + " " + str(val - 1)))
        liste.append(((x1 - 120, 555, x1, 595), "Jeu ->", "jouer"))

    else:
        textes = [("Instantané : " + ("on" if instantane else "off"), "instantane"), ("Pause : " + ("on" if pause_bot else "off"), "pause"), ("Jeu suivant", "suivant") if defi_fini else ("Abandon", "abandon")]
        larg = (x1 - x0 - 2 * 10) / 3
        for i, (texte, cmd) in enumerate(textes):
            bx = x0 + i * (larg + 10)
            liste.append(((bx, 655, bx + larg, 705), texte, cmd))

    return liste


def element_sous(x, y):
    """
    Renvoie (rectangle, commande) de l'élément sous le point (x, y),
    ou None. Les cases du plateau ont pour commande None : elle dépend
    de l'outil ou de l'annonce choisi (voir clic_plateau).
    """
    for rect, cmd, _ in elements_selection():
        if dans(x, y, rect):
            return rect, cmd

    for rect, _, cmd in boutons():
        if dans(x, y, rect):
            return rect, cmd

    case = case_de(x, y, *zone_plateau, taille)
    if case is not None:
        return coins_case(case[0], case[1], *zone_plateau, taille), None

    return None


def clic_plateau(li, col):
    """Transforme un clic sur la case (li, col) en commande texte."""
    l, c = str(li + 1), str(col + 1)

    if mode == "editeur":
        execution_commande("placer " + l + " " + c)
    elif outil_jeton is not None:
        execution_commande("jeton " + l + " " + c + " " + outil_jeton)
    elif annonce is not None:
        execution_commande("annoncer " + l + " " + c + " " + annonce)
    else:
        message("Choisissez d'abord une annonce", "red")


#----------------------------------------------------------------------
#----------------------------Manipulation------------------------------
#----------------------------------------------------------------------

def message(texte, couleur="black"):
    """Affiche un message dans la zone de commande."""
    global commande_retour, commande_retour_couleur
    commande_retour = texte
    commande_retour_couleur = couleur



def generer(taille_noyau=5, extension_x=1, extension_y=1):
    """
    Génère une grille valide : un noyau de taille_noyau x taille_noyau, agrandi
    de extension_x colonnes et extension_y lignes, complété par des trous (None).
    """
    n = taille_noyau
    #placement chat:
    c = list(range(n))
    random.shuffle(c)

    #placement souris:
    s = list(range(n))
    random.shuffle(s)
    #meme case
    for i in range(n):
        if s[i] == c[i]:
            if i == n-1:
                s[i], s[0] = s[0], s[i]
            else:
                s[i], s[i+1] = s[i+1], s[i]

    #couleur des chats et des souris:
    couleur_chat = couleurs[:n]
    random.shuffle(couleur_chat)
    couleur_souris = couleurs[:n]
    random.shuffle(couleur_souris)
    # chat de la ligne i en (i, c[i]) ; souris de la ligne j en (j, s[j])
    # interdit : même couleur et cases qui se touchent
    essais = 0
    while any(couleur_chat[i] == couleur_souris[j] and abs(i - j) <= 1 and abs(c[i] - s[j]) <= 1 for i in range(n) for j in range(n)):
        random.shuffle(couleur_souris)
        essais += 1
        print()
        if essais > 100:          # positions impossibles : on recommence tout
            return generer(taille_noyau, extension_x, extension_y)
    
    # animaux du noyau : [ligne, colonne, piece, couleur]
    animaux = []
    for i in range(n):
        animaux.append([i, c[i], 1, couleur_chat[i]])
        animaux.append([i, s[i], 2, couleur_souris[i]])

    #extension des colonnes :
    largeur, hauteur = n, n
    for _ in range(extension_x):
        j = random.randrange(largeur)         # colonne dupliquée
        for a in animaux:
            if a[1] > j:
                a[1] += 1                     # les colonnes à droite se décalent
            elif a[1] == j and random.random() < 0.5:
                a[1] += 1                     # 1 chance sur 2 de passer dans la copie
        largeur += 1

    #extension des lignes :
    for _ in range(extension_y):
        i = random.randrange(hauteur)         # ligne dupliquée
        for a in animaux:
            if a[0] > i:
                a[0] += 1
            elif a[0] == i and random.random() < 0.5:
                a[0] += 1
        hauteur += 1
    # fin de la partie extension des animaux

    sortie = [[(0, None)] * largeur for li in range(hauteur)]
    for li, col, piece, couleur in animaux:
        sortie[li][col] = (piece, couleur)

    #remplissage des cases vides : m cartes de couleur parmi les cases libres
    libres = [(li, col) for li in range(hauteur) for col in range(largeur) if sortie[li][col] == (0, None)]
    m = n * n - 2 * n
    choix = [0] * len(libres)
    for k in range(m):
        choix[k] = 1
    random.shuffle(choix)

    reste = []
    for couleur in couleurs[:n]:
        reste += [couleur] * (n - 2)     # chaque couleur a déjà son chat et sa souris
    random.shuffle(reste)

    for (li, col), carte in zip(libres, choix):
        if carte == 1:
            sortie[li][col] = (0, reste.pop())

    #mise au carré avec des None
    cote = max(largeur, hauteur)
    for ligne in sortie:
        ligne += [None] * (cote - largeur)
    while len(sortie) < cote:
        sortie.append([None] * cote)

    return sortie


def plateau_vide(n):
    return [[(0, None) for col in range(n)] for li in range(n)]


def copie_plateau(p):
    return [ligne[:] for ligne in p]


def lire_case(mots):
    """
    Lit "<li> <col>"  dans mots[1] et mots[2].
    Renvoie (li, col) à partir de 0, ou None si c'est mal
    """
    if len(mots) < 3 or not mots[1].isdigit() or not mots[2].isdigit():
        return None
    li, col = int(mots[1]) - 1, int(mots[2]) - 1
    if 0 <= li < taille and 0 <= col < taille:
        return li, col
    return None


def lire_entier(mots):
    """Renvoie l'entier mots[1]."""
    if len(mots) < 2:
        return None
    try:
        return int(mots[1])
    except ValueError:
        return None


def nombre_trouves(piece):
    """Nombre de pièces (1 chat, 2 souris) déjà retournées en mode jeu."""
    return sum(1 for li in range(taille) for col in range(taille) if revele[li][col] and plateau[li][col] is not None and plateau[li][col][0] == piece)


def demarre_jeu():
    """Passe en mode jeu si la grille est valide."""
    global mode, revele, jetons, erreurs, annonce, outil_jeton, vies
    global defi_fini, commandes_bot

    liste_erreurs = verif_plateau(plateau)
    if liste_erreurs:
        affiche_erreurs(liste_erreurs, "Grille non valide, le jeu ne démarre pas")
        return

    mode = "jeu"
    revele = [[False] * taille for li in range(taille)]
    # trous et cases blanches : rien à deviner, déjà retournés
    for li in range(taille):
        for col in range(taille):
            if plateau[li][col] is None or plateau[li][col] == (0, None):
                revele[li][col] = True
    jetons = [[set() for col in range(taille)] for li in range(taille)]
    erreurs = set()
    annonce = None
    outil_jeton = None
    vies = vies_init
    defi_fini = False
    commandes_bot = []

    # Au début du défi, un chat et une souris sont dévoilés
    for piece in (1, 2):
        cases = [(li, col) for li in range(taille) for col in range(taille) if plateau[li][col] is not None and plateau[li][col][0] == piece]
        li, col = random.choice(cases)
        revele[li][col] = True

    message("Défi de Joueur " + str(joueur_defi + 1) + " : un chat et une souris sont dévoilés. À vous !", "green")


def coup_bot():
    """
    Choisit les prochains coups du bot avec nos règles et renvoie la liste
    des commandes, par exemple ["annoncer 2 3 vide", "annoncer 4 1 chat"].
    Le bot ne regarde que les couleurs des cartes cachées et les cartes retournées.
      1. Règles sûres : on renvoie tous les coups sûrs trouvés.
      2. Sinon, règles de chance : un seul coup.
    """
    # Couleurs du plateau
    couleurs_plateau = []
    for li in range(taille):
        for col in range(taille):
            if plateau[li][col] is not None and plateau[li][col][1] is not None and plateau[li][col][1] not in couleurs_plateau:
                couleurs_plateau.append(plateau[li][col][1])

    # Pour chaque couleur : ses cases cachées et ses animaux trouvés (1 chat, 2 souris)
    cachees = {}
    trouves = {}
    for couleur in couleurs_plateau:
        cachees[couleur] = []
        trouves[couleur] = []
    for li in range(taille):
        for col in range(taille):
            if plateau[li][col] is None or plateau[li][col][1] is None:
                continue
            couleur = plateau[li][col][1]
            if not revele[li][col]:
                cachees[couleur].append((li, col))
            elif plateau[li][col][0] != 0:
                trouves[couleur].append(plateau[li][col][0])

    # Règle 4 : croix "non chat" (vert) / "non souris" (gris) autour des animaux trouvés
    non_chat = set()
    non_souris = set()
    non = [None, non_chat, non_souris]          # non[1] = non chat, non[2] = non souris
    for li in range(taille):
        for col in range(taille):
            if not revele[li][col] or plateau[li][col] is None or plateau[li][col][0] == 0:
                continue
            piece, couleur = plateau[li][col]
            autre = 3 - piece                   # chat (1) <-> souris (2)
            for c in couleurs_plateau:
                for (l2, c2) in cachees[c]:
                    # même ligne, même colonne ou même couleur : pas le même animal
                    if l2 == li or c2 == col or c == couleur:
                        non[piece].add((l2, c2))
                    # Règle 1 : à côté d'un animal de sa couleur, pas l'autre animal
                    if c == couleur and abs(l2 - li) <= 1 and abs(c2 - col) <= 1:
                        non[autre].add((l2, c2))

    # On pose les marqueurs qui manquent : vert = non chat, gris = non souris
    marqueurs = []
    for (li, col) in sorted(non_chat):
        if "vert" not in jetons[li][col]:
            marqueurs.append("jeton " + str(li + 1) + " " + str(col + 1) + " vert")
    for (li, col) in sorted(non_souris):
        if "gris" not in jetons[li][col]:
            marqueurs.append("jeton " + str(li + 1) + " " + str(col + 1) + " gris")
    if marqueurs != []:
        return marqueurs

    # Le bot lit ses marqueurs sur le plateau
    non_chat = set((li, col) for li in range(taille) for col in range(taille) if "vert" in jetons[li][col])
    non_souris = set((li, col) for li in range(taille) for col in range(taille) if "gris" in jetons[li][col])
    non = [None, non_chat, non_souris]

    # 1. Règles sûres
    coups = []
    for couleur in couleurs_plateau:
        manquants = [p for p in (1, 2) if p not in trouves[couleur]]

        # Règles 1, 3 et 5 : ni chat ni souris -> vide
        for (li, col) in cachees[couleur]:
            if (li, col) in non_chat and (li, col) in non_souris:
                coups.append("annoncer " + str(li + 1) + " " + str(col + 1) + " vide")

        # Règles 2 et 7 : une seule case possible pour un animal -> il est là
        for p in manquants:
            possibles = [case for case in cachees[couleur] if case not in non[p]]
            if len(possibles) == 1:
                li, col = possibles[0]
                coups.append("annoncer " + str(li + 1) + " " + str(col + 1) + " " + ("chat" if p == 1 else "souris"))

        # Règle 6 : autant de cases cachées que d'animaux manquants -> "non chat" = souris
        if len(cachees[couleur]) == len(manquants) == 2:
            for (li, col) in cachees[couleur]:
                if (li, col) in non_chat:
                    coups.append("annoncer " + str(li + 1) + " " + str(col + 1) + " souris")
                elif (li, col) in non_souris:
                    coups.append("annoncer " + str(li + 1) + " " + str(col + 1) + " chat")

    # on enlève les doublons
    sans_doublons = []
    for coup in coups:
        if coup not in sans_doublons:
            sans_doublons.append(coup)
    if sans_doublons != []:
        return sans_doublons

    # 2. Règles de chance : on attaque la couleur la moins cachée qui a un animal manquant
    meilleure = None
    for couleur in couleurs_plateau:
        if len(trouves[couleur]) < 2 and cachees[couleur] != []:
            if meilleure is None or len(cachees[couleur]) < len(cachees[meilleure]):
                meilleure = couleur
    if meilleure is None:
        return []

    manquants = [p for p in (1, 2) if p not in trouves[meilleure]]
    if len(cachees[meilleure]) > len(manquants):
        # il reste des vides : on annonce vide, de préférence sur une case avec un "non"
        for (li, col) in cachees[meilleure]:
            if (li, col) in non_chat or (li, col) in non_souris:
                return ["annoncer " + str(li + 1) + " " + str(col + 1) + " vide"]
        li, col = cachees[meilleure][0]
        return ["annoncer " + str(li + 1) + " " + str(col + 1) + " vide"]

    # que des animaux cachés (chat ou souris) : on choisit chat
    li, col = cachees[meilleure][0]
    return ["annoncer " + str(li + 1) + " " + str(col + 1) + " chat"]


def fin_defi(gagne):
    """Termine le défi : le bot a trouvé tous les animaux (gagne) ou n'a plus de vies."""
    global defi_fini, revele, score_bot

    defi_fini = True

    if gagne:
        score_bot += vies
        message("Le bot a résolu votre grille ! Il marque " + str(vies) + " point(s).\nCliquez sur Jeu suivant.", "red")
    else:
        scores[0] += vies_init
        revele = [[True] * taille for li in range(taille)]
        message("Le bot a perdu ! Vous marquez " + str(vies_init) + " point(s).\nCliquez sur Jeu suivant.", "green")


def affiche_erreurs(liste_erreurs, titre):
    """Affiche jusqu'à 3 erreurs dans la zone de commande."""
    for e in liste_erreurs:
        print(e)
    texte = titre + " :\n" + "\n".join(liste_erreurs[:3])
    if len(liste_erreurs) > 3:
        texte += "\n... et " + str(len(liste_erreurs) - 3) + " autre(s) (voir la console)"
    message(texte, "red")


def touche_commande(touche):
    """
    ajoute la touche à la commande, Retour arrière efface, Entrée exécute
    la commande puis la vide
    """
    global commande
    if touche == "Return":
        print("commande :", commande)
        execution_commande(commande)
        commande = ""
    elif touche == "BackSpace":
        commande = commande[:-1]
    elif touche == "space":
        commande = commande + " "
    elif len(touche) == 1:
        commande = commande + touche


AIDE_EDITEUR = ("charger <nom> | sauvegarder <nom> | nouvelle [n]| generer [n]| verifier\n" "choisir chat|souris|gomme|trou | couleur <nom> | placer <li> <col>\n" "annuler | effacer | vies <n> | joueurs <n> | jouer | resetall")

AIDE_JEU = ("choisir chat|souris|vide|gomme|vert|gris|blanc\n" "annoncer <li> <col> <chat|souris|vide>\n" "jeton <li> <col> <vert|gris|blanc|gomme> | abandon | editer")


def execution_commande(txt):
    """
    Exécute une commande texte. Tous les clics passent aussi par ici.
    """
    mots = txt.split()

    if not mots:
        return

    message("")     # efface le message précédent

    if mots[0] == "aide":
        message(AIDE_EDITEUR if mode == "editeur" else AIDE_JEU)
    elif mode == "editeur":
        commande_editeur(mots)
    else:
        commande_jeu(mots)


def commande_editeur(mots):
    """Commandes disponibles en mode éditeur."""
    global plateau, taille, outil, couleur_choisie, historique
    global vies_init, nb_joueurs, scores, joueur_defi

    if mots[0] == "charger":
        if len(mots) == 1:
            message("Erreur : veuillez entrer un nom pour le plateau à charger", "red")
        else:
            try:
                plateau = charge(mots[1])
                taille = len(plateau)
                historique = []
                message("Plateau " + mots[1] + " chargé avec succès", "green")
            except (FileNotFoundError, KeyError, EOFError):
                message("Erreur : plateau introuvable : " + mots[1], "red")

    elif mots[0] == "sauvegarder":
        if len(mots) == 1:
            message("Erreur : veuillez entrer un nom pour le plateau", "red")
        else:
            sauvegarde(mots[1], plateau)
            message("Plateau " + mots[1] + " sauvegardé avec succès", "green")

    elif mots[0] == "nouvelle":
        n = taille if len(mots) == 1 else lire_entier(mots)
        if n is None or not TAILLE_MIN <= n <= TAILLE_MAX:
            message("Erreur : la taille doit être comprise entre " + str(TAILLE_MIN) + " et " + str(TAILLE_MAX), "red")
        else:
            taille = n
            plateau = plateau_vide(taille)
            historique = []
            if couleur_choisie not in couleurs[:taille]:
                couleur_choisie = None
            message("Nouvelle grille vide : " + str(taille) + " couleurs, " + str(taille) + " x " + str(taille), "green")

    elif mots[0] == "resetall":
        reset()
        taille = 5
        plateau = plateau_vide(taille)
        historique = []
        message("Le fichier de sauvegarde a été réinitialisé")

    elif mots[0] == "verifier":
        liste_erreurs = verif_plateau(plateau)
        if liste_erreurs:
            affiche_erreurs(liste_erreurs, "Grille invalide")
        else:
            message("Grille valide ! Vous pouvez lancer le jeu.", "green")

    elif mots[0] == "choisir":
        if len(mots) < 2 or mots[1] not in ("chat", "souris", "gomme", "trou"):
            message("Erreur : choisir chat | souris | gomme | trou", "red")
        elif outil == mots[1]:
            outil = None            # un second clic désélectionne
        else:
            outil = mots[1]

    elif mots[0] == "couleur":
        if len(mots) < 2 or mots[1] not in couleurs[:int(tailles_jouables ** 0.5)]:
            message("Erreur : couleur inconnue pour cette grille", "red")
        elif couleur_choisie == mots[1]:
            couleur_choisie = None
        else:
            couleur_choisie = mots[1]

    elif mots[0] == "placer":
        case = lire_case(mots)
        if case is None:
            message("Erreur : placer <li> <col> (de 1 à " + str(taille) + ")", "red")
        elif outil is None and couleur_choisie is None:
            message("Choisissez un outil ou une couleur", "red")
        else:
            li, col = case
            piece, couleur = plateau[li][col] or (0, None)
            if outil == "gomme":
                piece, couleur = 0, None
            if outil == "trou":
                if plateau[li][col] is not None:
                    historique.append(copie_plateau(plateau))
                    plateau[li][col] = None
                return
            if outil is not None:
                piece = {"chat": 1, "souris": 2, "gomme": 0}[outil]
            if couleur_choisie is not None and outil != "gomme":
                couleur = couleur_choisie
            if (piece, couleur) != plateau[li][col]:
                historique.append(copie_plateau(plateau))
                plateau[li][col] = (piece, couleur)

    elif mots[0] == "annuler":
        if historique:
            plateau = historique.pop()
            message("Dernier placement annulé")
        else:
            message("Rien à annuler", "red")

    elif mots[0] == "effacer":
        historique.append(copie_plateau(plateau))
        plateau = plateau_vide(taille)
        message("Toutes les cases ont été effacées")

    elif mots[0] == "vies":
        n = lire_entier(mots)
        if n is None or not 1 <= n <= 10:
            message("Erreur : le nombre de vies doit être entre 1 et 10", "red")
        else:
            vies_init = n
            message("Nombre de vies : " + str(n), "green")

    elif mots[0] == "joueurs":
        n = lire_entier(mots)
        if n is None or not 2 <= n <= 8:
            message("Erreur : le nombre de joueurs doit être entre 2 et 8", "red")
        else:
            nb_joueurs = n
            scores = [0] * n
            joueur_defi = 0
            message("Nombre de joueurs : " + str(n) + " (scores remis à zéro)", "green")

    elif mots[0] == "jouer":
        demarre_jeu()

    elif mots[0] == "generer":
        # generer [n] [extension_x] [extension_y]
        valeurs = [5, 0, 0]
        for k in range(1, min(len(mots), 4)):
            valeurs[k - 1] = int(mots[k]) if mots[k].isdigit() else -1
        n, ex, ey = valeurs
        if not TAILLE_MIN <= n <= TAILLE_MAX or ex < 0 or ey < 0 or max(n + ex, n + ey) > TAILLE_MAX:
            message("Erreur : generer [n] [extension_x] [extension_y], n entre 3 et 16, grille de 16 maximum", "red")
        else:
            plateau = generer(n, ex, ey)
            taille = len(plateau)

    elif mots[0] in ("annoncer", "jeton", "abandon", "editer"):
        message("Erreur : commande " + mots[0] + " disponible en mode jeu", "red")

    else:
        message("Commande inconnue : " + mots[0], "red")


def commande_jeu(mots):
    """Commandes disponibles en mode jeu."""
    global mode, annonce, outil_jeton, vies, joueur_defi
    global instantane, pause_bot, delai_bot

    if mots[0] == "choisir":
        if len(mots) < 2:
            message("Erreur : choisir <annonce ou jeton>", "red")
        elif mots[1] in PIECES:
            annonce = None if annonce == mots[1] else mots[1]
            outil_jeton = None
        elif mots[1] in JETONS or mots[1] == "gomme":
            outil_jeton = None if outil_jeton == mots[1] else mots[1]
            annonce = None
        else:
            message("Erreur : " + mots[1] + " n'est ni une annonce ni un jeton", "red")

    elif mots[0] == "annoncer":
        case = lire_case(mots)
        if case is None or len(mots) < 4 or mots[3] not in PIECES:
            message("Erreur : annoncer <li> <col> <chat|souris|vide>", "red")
        elif defi_fini:
            message("Le défi est terminé : revenez à l'éditeur")
        else:
            li, col = case
            if revele[li][col]:
                message("Cette carte est déjà retournée")
                return
            revele[li][col] = True
            jetons[li][col] = set()
            piece = plateau[li][col][0]

            if piece == PIECES[mots[3]]:
                message("Bien vu : c'était " + NOMS_PIECES[piece] + " !", "green")
            else:
                vies -= 1
                erreurs.add((li, col))
                message("Raté : c'était " + NOMS_PIECES[piece] + ". Il reste " + str(vies) + " vie(s).", "red")

            nb_animaux = sum(1 for ligne in plateau for case in ligne if case is not None and case[0] == 1)
            if nombre_trouves(1) == nb_animaux and nombre_trouves(2) == nb_animaux:
                fin_defi(True)
            elif vies == 0:
                fin_defi(False)

    elif mots[0] == "jeton":
        case = lire_case(mots)
        if case is None or len(mots) < 4 or \
                (mots[3] not in JETONS and mots[3] != "gomme"):
            message("Erreur : jeton <li> <col> <vert|gris|blanc|gomme>", "red")
        else:
            li, col = case
            if revele[li][col]:
                message("On ne pose des jetons que sur des cartes cachées")
            elif mots[3] == "gomme":
                jetons[li][col] = set()
            elif mots[3] in jetons[li][col]:
                jetons[li][col].discard(mots[3])   # second clic : retire
            else:
                jetons[li][col].add(mots[3])

    elif mots[0] == "instantane":
        instantane = not instantane
        delai_bot = 0 if instantane else 1
        message("Instantané : " + ("on" if instantane else "off"), "green")

    elif mots[0] == "pause":
        pause_bot = not pause_bot
        message("Pause : " + ("on" if pause_bot else "off"), "green")

    elif mots[0] == "suivant":
        # sauvegarde, lance un nouveau bot solveur puis ferme celui-ci
        sauvegarder_parametre()
        lancer("bot_solveur.py")
        time.sleep(0.5)
        fltk.ferme_fenetre()
        exit()

    elif mots[0] == "abandon":
        if defi_fini:
            message("Le défi est déjà terminé")
        else:
            fin_defi(False)

    elif mots[0] == "editer":
        mode = "editeur"
        if defi_fini:
            joueur_defi = (joueur_defi + 1) % nb_joueurs
            message("Au tour de Joueur " + str(joueur_defi + 1) + " de préparer un défi", "green")
        else:
            message("Défi interrompu, retour à l'éditeur")

    elif mots[0] in ("charger", "sauvegarder", "nouvelle", "verifier", "placer", "couleur", "annuler", "effacer", "vies", "joueurs", "jouer", "resetall"):
        message("Erreur : commande " + mots[0] + " disponible dans l'éditeur", "red")

    else:
        message("Commande inconnue : " + mots[0], "red")


#----------------------------------------------------------------------
#----------------------------Dessine tout-------------------------------
#----------------------------------------------------------------------

def dessine_plateau():
    """Plateau principal (éditeur : tout visible ; jeu : cartes cachées)."""
    for li in range(taille):
        for col in range(taille):

            ax, ay, bx, by = coins_case(li, col, *zone_plateau, taille)
            if plateau[li][col] is None:
                continue            # les trous sont dessinés à la fin, par-dessus la grille
            type_piece, couleur = plateau[li][col]
            t = bx - ax

            # Cases sans couleur en blanc pour les distinguer du fond
            affiche_rectangle(ax, ay, bx, by, remplissage=couleur if couleur else "white")

            if mode == "editeur" or revele[li][col]:
                if type_piece in IMAGES:
                    m = t * 0.08
                    affiche_image(ax + m, ay + m, bx - m, by - m, IMAGES[type_piece])
                if mode == "jeu" and (li, col) in erreurs:
                    affiche_rectangle(ax + 3, ay + 3, bx - 3, by - 3, couleur="red", epaisseur=4)
            else:
                affiche_texte((ax + bx) / 2, (ay + by) / 2, "?", t * 0.45, ancrage="center")
                # Jetons dans les coins
                r = t * 0.1
                positions = {"vert": (ax + 1.5 * r, ay + 1.5 * r), "gris": (bx - 1.5 * r, ay + 1.5 * r), "blanc": (ax + 1.5 * r, by - 1.5 * r)}
                for nom in ("vert", "gris", "blanc"):
                    if nom in jetons[li][col]:
                        x, y = positions[nom]
                        affiche_cercle(x, y, r, JETONS[nom])

    affiche_grille(*zone_plateau, taille)

    # Trous dessinés en dernier pour cacher les traits de la grille
    for li in range(taille):
        for col in range(taille):
            if plateau[li][col] is None:
                ax, ay, bx, by = coins_case(li, col, *zone_plateau, taille)
                affiche_rectangle(ax, ay, bx, by, couleur=COULEUR_FOND, remplissage=COULEUR_FOND, epaisseur=4)


def dessine_selection():
    """Colonne fixe et grille carrée."""
    for rect, cmd, selectionne in elements_selection():
        nom = cmd.split()[1]
        x0, y0, x1, y1 = rect
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

        if cmd.startswith("couleur"):
            affiche_rectangle(*rect, remplissage=nom)
        elif nom == "trou":
            affiche_rectangle(*rect, remplissage=COULEUR_FOND)
        else:
            affiche_rectangle(*rect, remplissage="white")

        if nom == "chat":
            affiche_image(x0 + 8, y0 + 8, x1 - 8, y1 - 8, IMAGES[1])
        elif nom == "souris":
            affiche_image(x0 + 8, y0 + 8, x1 - 8, y1 - 8, IMAGES[2])
        elif nom in ("gomme", "vide"):
            affiche_texte(cx, cy, nom.capitalize(), 19 if nom == "gomme" else 22, ancrage="center")
        elif nom in JETONS:
            affiche_cercle(cx, cy, (x1 - x0) * 0.25, JETONS[nom])

        if selectionne:
            affiche_rectangle(x0 + 3, y0 + 3, x1 - 3, y1 - 3, epaisseur=5)


def dessine_boutons():
    for rect, texte, cmd in boutons():
        x0, y0, x1, y1 = rect
        affiche_rectangle(*rect, remplissage="white")
        affiche_texte((x0 + x1) / 2, (y0 + y1) / 2, texte, 15, ancrage="center")

    if mode == "editeur":
        x0 = zone_colonne[0]
        reglages = [("Taille", str(taille) + " x " + str(taille)), ("Vies", str(vies_init) + " vie(s)"), ("Joueurs", str(nb_joueurs) + " joueurs")]
        for i, (titre, valeur) in enumerate(reglages):
            affiche_texte(x0 + i * 125, 530, titre, 13)
            affiche_texte(x0 + i * 125, 600, valeur, 13)
        affiche_texte(x0 + 375, 530, "Couleurs : " + str(int(tailles_jouables ** 0.5)), 13)


def dessine_info():
    """Panneau d'informations du mode jeu."""
    x0, y0, x1, y1 = zone_info
    affiche_rectangle(*zone_info, remplissage="white")

    equipe = ", ".join("Joueur " + str(j + 1) for j in range(nb_joueurs) if j != joueur_defi)
    coeurs = "♥" * vies + "♡" * (vies_init - vies)
    texte_scores = "J1=" + str(scores[0]) + "  Bot=" + str(score_bot)

    affiche_texte(x0 + 15, y0 + 15, "Défi proposé par : Joueur " + str(joueur_defi + 1), 15)
    affiche_texte(x0 + 15, y0 + 50, "Équipe : " + equipe, 14)
    affiche_texte(x0 + 15, y0 + 85, "Vies : " + coeurs + "  (" + str(vies) + " / " + str(vies_init) + ")", 15, "red")
    affiche_texte(x0 + 15, y0 + 125, "Scores : " + texte_scores, 14)

    affiche_texte(x0 + 300, y0 + 15, "Chats trouvés : " + str(nombre_trouves(1)) + " / " + str(taille), 14)
    affiche_texte(x0 + 300, y0 + 50, "Souris trouvées : " + str(nombre_trouves(2)) + " / " + str(taille), 14)


def dessine_tout():
    global tailles_jouables

    tailles_jouables = sum(1 for ligne in plateau for case in ligne if case is not None)

    fltk.efface_tout()

    fltk.rectangle(0, 0, fltk.largeur_fenetre(), fltk.hauteur_fenetre(), couleur=COULEUR_FOND, remplissage=COULEUR_FOND)

    dessine_plateau()
    dessine_selection()
    dessine_boutons()
    if mode == "jeu":
        dessine_info()

    # Zone de commande
    affiche_rectangle(*zone_commande, remplissage="white")
    affiche_texte(zone_commande[0] + 15, zone_commande[1] + 10, "> " + commande, 15)
    affiche_texte(zone_commande[0] + 15, zone_commande[1] + 38, commande_retour, 12, commande_retour_couleur)

    # Cadre noir autour de l'élément survolé
    if survol is not None:
        affiche_rectangle(*survol, epaisseur=3)

    fltk.mise_a_jour()


#------------------------------------ ---------------------------------
#------------------------------Main-------------------------------------
#----------------------------------------------------------------------

if __name__ == "__main__":

    fltk.cree_fenetre(TAILLE_ECRAN[0], TAILLE_ECRAN[1], redimension=True)

    charger_parametre()

    prochain_coup = time.time()  # heure de la dernière action du bot

    dessine_tout()

    while True:

        ev = fltk.donne_ev()            # ne bloque pas : None s'il ne se passe rien
        typeEv = fltk.type_ev(ev)

        if typeEv == "Quitte":
            sauvegarder_parametre_defaut()
            break

        elif typeEv == "Redimension":
            echelle = min(fltk.largeur_fenetre() / LARG, fltk.hauteur_fenetre() / HAUT)

            origine = ((fltk.largeur_fenetre() - LARG * echelle) / 2, (fltk.hauteur_fenetre() - HAUT * echelle) / 2)

            dessine_tout()

        elif typeEv == "ClicGauche":

            x, y = vers_virtuel(fltk.abscisse(ev), fltk.ordonnee(ev))
            element = element_sous(x, y)

            if element is not None:
                rect, cmd = element
                if cmd is not None:
                    execution_commande(cmd)
                elif mode == "editeur":          # en jeu, c'est le bot qui joue
                    li, col = case_de(x, y, *zone_plateau, taille)
                    clic_plateau(li, col)

                element = element_sous(x, y)
                survol = element[0] if element is not None else None

            dessine_tout()

        elif typeEv == "Touche":
            touche_commande(fltk.touche(ev))
            dessine_tout()

        # Horloge du bot : une action toutes les delai_bot secondes
        elif mode == "jeu" and not defi_fini and not pause_bot and time.time() - prochain_coup >= 0:
            if commandes_bot == []:
                commandes_bot = coup_bot()
            if commandes_bot != []:
                execution_commande(commandes_bot.pop(0))
            prochain_coup = time.time() + delai_bot

            dessine_tout()

        fltk.mise_a_jour()              # à chaque tour : récupère les clics, touches, etc.
        time.sleep(0.02)                # environ 50 tours par seconde

    fltk.ferme_fenetre()
