
## Morpion Avancé
Morpion Avancé est un jeu de morpion stratégique développé en Python où les pions s'affrontent dans des combats épiques. Contrairement au morpion classique, ce jeu propose une version "avancée" où les morpions sont actifs durant la partie avec des mécaniques de combat.

## Lancer l'app :
1. Cloner le dépôt :
   git clone https://forge.univ-lyon1.fr/p2509822/bdw-jeu-de-morpion-avance.git

2. Naviguer dans le répertoire du projet :
   cd bdw-jeu-de-morpion-avanc

2. Configurer un environnement virtuel (optionnel mais recommandé) :
   python -m venv venv
   source venv/bin/activate  # Sur Windows : venv\Scripts\activate

3. Installer les dépendances :
   pip install -r requirements.ai

4. Lancer le serveur :
    python3 server.py .


## Règles du Jeu
Version Normale :
 -Aligner une rangée de morpions (horizontalement, verticalement ou en diagonale)
 -remière équipe à réussir gagne
Version Avancée :
Une équipe gagne si elle :

1-Aligne une rangée complète de morpions
2-Élimine tous les morpions adverses
3-L'adversaire ne peut plus faire d'action

-Caractéristiques des Morpions
**Points de Vie (PV) : Santé du morpion
**Points d'Attaque (PA) : Dégâts infligés
**Points de Mana (PM) : Ressource pour lancer des sorts
**Points de Réussite (PR) : Probabilité de succès des actions

Sorts Disponibles :
 Boule de Feu : 3 dégâts (coût: 2 mana)
 Soin : +2 PV (coût: 1 mana)
 Armageddon : Détruit une case entière (coût: 5 mana)


### Structure du Projet
bdw-jeu-de-morpion-avance/
├── controleurs/          # Logique métier
│   ├── accueil.py
│   ├── creer_equipe.py
│   ├── config.py
│   ├── tour.py
│   ├── tour_avance.py
│   └── ...
├── model/               
│   └── model.py
├── templates/           
│   ├── base.html
│   ├── accueil.html
│   ├── tour.html
│   ├── tour_avance.html
│   └── ...
├── static/             
├── bd.sql              
├── routes.toml        
└── config-bd.toml   

