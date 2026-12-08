=====================================================================
                    CHATS ET SOURIS - QR Corp
=====================================================================
Projet 1 - L1 Mathématiques-Informatique - Université Gustave Eiffel
Client      : Game Fan-Attic
Auteurs     : Quentin LÉONARD, Ruben TORRES DE LIMA (QR Corp)
Version     : finale - janvier 2027
Licence     : MIT (voir licence.txt)

Adaptation logicielle du jeu de plateau "Chats et souris" : un joueur
cache des chats et des souris dans une grille de cartes colorées, les
autres doivent les retrouver avant d'avoir épuisé leurs vies.


---------------------------------------------------------------------
PRÉREQUIS
---------------------------------------------------------------------
- Python 3.13 (version utilisée pour le développement et les tests ;
  tkinter est inclus dans Python).
- Aucune autre installation : fltk.py et les images sont fournis.


---------------------------------------------------------------------
INSTALLATION ET LANCEMENT
---------------------------------------------------------------------
1. Décompresser l'archive .zip.
2. Ouvrir un terminal dans le dossier décompressé.
3. Taper la commande :
       python main.py
   (sous Linux / macOS : python3 main.py)

La fenêtre est redimensionnable et garde le format 16/9.


---------------------------------------------------------------------
UTILISATION
---------------------------------------------------------------------
Tout se fait à la souris. Chaque action peut aussi être tapée dans la
zone de commande (en bas à droite), puis validée avec Entrée.
Tapez "aide" pour afficher la liste des commandes.

Mode éditeur (préparation du défi) :
  - choisir un outil (Chat, Souris, Gomme) et/ou une couleur, puis
    cliquer sur une case du plateau ;
  - Valider vérifie les règles, Annuler annule le dernier placement,
    Effacer tout vide la grille ;
  - + / - règlent la taille (3 à 16 couleurs), les vies et le nombre
    de joueurs ; Jeu -> lance le défi si la grille est valide.

Mode jeu (résolution du défi) :
  - choisir une annonce (Chat, Souris, Vide) puis cliquer sur une
    carte cachée ; une annonce fausse fait perdre une vie ;
  - les jetons (vert, gris, blanc) servent de pense-bête, la gomme
    les retire ;
  - <- Éditeur revient à l'éditeur, Abandon termine le défi.

Commandes de l'éditeur :
  charger <nom>          charge une grille sauvegardée
  sauvegarder <nom>      sauvegarde la grille actuelle
  nouvelle [n]           grille vide de n couleurs (n x n cases)
  generer [n]            génère une grille valide au hasard
  verifier               vérifie les règles
  choisir chat|souris|gomme
  couleur <nom>          choisit la couleur
  placer <li> <col>      place la carte choisie (cases numérotées à
                         partir de 1)
  annuler | effacer | vies <n> | joueurs <n> | jouer | resetall

Commandes du mode jeu :
  choisir chat|souris|vide|gomme|vert|gris|blanc
  annoncer <li> <col> <chat|souris|vide>
  jeton <li> <col> <vert|gris|blanc|gomme>
  abandon | editer

Grilles d'exemple fournies dans "data" (commande charger) :
  exemple, exemple3 à exemple8 (le chiffre est la taille),
  lignes, colonnes, diagonales, latin, spirale, serpent, zigzag
  (en 5 x 5, ou en 7 x 7 avec un 7 à la fin : spirale7...), hard (10 x 10).


---------------------------------------------------------------------
ARCHITECTURE DU PROGRAMME
---------------------------------------------------------------------
main.py        Programme principal. Il est découpé en sections :
                 - Constantes et variables globales ;
                 - Redimensionnement (passage entre l'espace virtuel
                   1600 x 900 et la fenêtre réelle) ;
                 - Fonctions de dessin ;
                 - Sauvegarde et chargement (pickle) ;
                 - Vérification des règles (verif_plateau) ;
                 - Géométrie (case sous la souris, coins d'une case) ;
                 - Éléments cliquables (sélection, boutons) ;
                 - Manipulation (génération, mode jeu, commandes :
                   toutes les actions passent par execution_commande) ;
                 - Dessin de l'écran complet ;
                 - Boucle principale (événements fltk).
fltk.py        Module graphique fourni par l'Université Gustave Eiffel.
images/        Images des pièces (cat.png, mouse.png).
data           Fichier de sauvegarde des grilles (format pickle).
licence.txt    Licence MIT du projet.
README.txt     Ce fichier.

Structure d'une grille : liste de listes, plateau[ligne][colonne] est
un tuple (pièce, couleur) avec pièce = 0 (rien), 1 (chat), 2 (souris)
et couleur un nom de la liste COULEURS (ou None si la case est vide).


---------------------------------------------------------------------
BUGS CONNUS
---------------------------------------------------------------------
- (à compléter avant le rendu)


---------------------------------------------------------------------
LIMITES
---------------------------------------------------------------------
- Le fichier data doit rester dans le même dossier que main.py.
- La commande resetall efface toutes les grilles sauvegardées.
