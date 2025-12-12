from model.model import *
from logzero import logger
import math

# Initialisation des messages et données de base
SESSION['message_config'] = ''
SESSION['morpions'] = get_instances(SESSION['CONNEXION'], 'morpion')

# Contrôleur pour la page de jeu avancé (jour)
teams = []

try:
    conn = None
    if 'SESSION' in globals() and SESSION.get('CONNEXION'):
        conn = SESSION['CONNEXION']

    # Par défaut aucune équipe
    equipes = []
    grid_taille = None

    if conn:
        # Récupérer le nombre d'instances 'partie' et considérer la dernière id = count
        cnt = count_instances(conn, 'partie') or []
        nb_parties = int(cnt[0][0]) if cnt and len(cnt) > 0 and cnt[0][0] is not None else 0

        if nb_parties > 0:
            last_partie_id = nb_parties
            partie = get_partie(conn, last_partie_id) or []
            if partie:
                # Colonne id_config dans la table partie (id_partie, date_debut, date_fin, id_eq_gagnante, id_config)
                id_config = partie[0][4] if len(partie[0]) > 4 else None
                if id_config is not None:
                    cfg = get_config(conn, id_config) or []
                    if cfg and len(cfg[0]) > 1:
                        # config: id_config, taille, date_config, max_tours
                        grid_taille = cfg[0][1]

            # Récupérer les équipes liées à cette dernière partie
            equipes = get_equipes_for_partie(conn, last_partie_id) or []

    # Construire la structure teams en récupérant les morpions de chaque équipe
    for e in equipes:
        id_e = e[0]
        nom = e[1] if len(e) > 1 else ''
        couleur = e[2] if len(e) > 2 else ''
        morps = []
        try:
            if conn:
                morps = get_morpions_for_equipe(conn, id_e) or []
        except Exception as ex:
            logger.error("Erreur chargement morpions pour équipe %s: %s", id_e, ex)
            morps = []

        teams.append({
            'id': id_e,
            'nom': nom,
            'couleur': couleur,
            'morpions': morps,
        })

    if 'SESSION' in globals():
        SESSION['tour_teams'] = teams
        SESSION['last_partie_grid'] = grid_taille

except Exception as e:
    logger.error("Erreur contrôleur jour: %s", e)


grille_taille = int(math.sqrt(grid_taille)) if grid_taille else 0

SESSION['cases_occupees_avancee'] = recuperer_cases_occupees_avancee(SESSION['CONNEXION'], grille_taille)
SESSION['couleurMap'] = {
    'Rouge': '#e74c3c',
    'Vert': '#27ae60',
    'Bleu': '#3498db',
    'Jaune': '#f39c12',
    'Magenta': '#e84393',
    'Cyan': '#1abc9c',
    'Orange': '#e67e22',
    'Violet': '#9b59b6',
    'Vert Foncé': '#1e5631',
    'Bleu Marine': '#003d7a',
    'Rose': '#ff69b4',
    'Marron': '#8b4513',
    'Gris': '#7f8c8d',
    'Blanc': '#ecf0f1',
    'Noir': '#2c3e50',
    'Or': '#ffd700',
    'Argent': '#c0c0c0',
    'Rouge Foncé': '#8b0000',
    'Bleu Clair': '#87ceeb',
    'Turquoise': '#40e0d0'
}

SESSION['liste_des_equipes'] = get_instances(SESSION['CONNEXION'], 'equipe')
SESSION['nb_joueur_avancee'] = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))
SESSION['morpion_placee_avancee'] = []
SESSION['grille_avancee'] = get_grille_avancee(SESSION['CONNEXION'], grille_taille)
SESSION['morpions'] = get_instances(SESSION['CONNEXION'], 'morpion')
SESSION['eq_gagne'], SESSION['id_equipe_gagnante'] = verifier_victoire_avancee(SESSION['CONNEXION'], grille_taille, grille_taille)


SESSION['action_type'] = None  
SESSION['message_action'] = ''
SESSION['morpion_selectionne'] = None
SESSION['sort_selectionne'] = None

# Enlever les morpions qui sont sur la grille des tableaux teams
if SESSION['grille_avancee']:
    SESSION['taille_grille'] = grille_taille
    for cell in SESSION['grille_avancee']:
        id_morpion_grille = cell[2]
        id_equipe_grille = cell[3]
        etat_cell = cell[4]
        
        if etat_cell == 'occupe' and id_morpion_grille is not None:
            # Trouver et supprimer le morpion du team correspondant
            for team in SESSION['tour_teams']:
                if team['id'] == id_equipe_grille:
                    # Enlever le morpion de la liste des morpions du team
                    team['morpions'] = [m for m in team['morpions'] if m[0] != id_morpion_grille]
                    break

# Vérifier les conditions de fin de partie
grille_pleine = verifier_grille_pleine_avancee(SESSION['CONNEXION'], grille_taille)
nb_tours = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))
SESSION['partie_finie'] = SESSION['eq_gagne'] or grille_pleine or (nb_tours >= int(cfg[0][3]))

if SESSION['partie_finie'] and (nb_tours < int(cfg[0][3])):
    terminer_partie(SESSION['CONNEXION'], int(partie[0][0]), int(SESSION['id_equipe_gagnante']))
    print("Partie avancée terminée.")

# Gestion des requêtes POST pour les actions de jeu
if POST:
    SESSION['verifier_post']=POST

    # Action 1: PLACEMENT d'un morpion
    if 'case' in POST and ('choix_equipe1' in POST or 'choix_equipe2' in POST):
        case_selectionnee = POST['case']
        SESSION['morpion_placee_avancee'] = POST.get('choix_equipe1') or POST.get('choix_equipe2')
        SESSION['id_morpion_placee'] = int(SESSION['morpion_placee_avancee'][0].split(',')[1])
        SESSION['id_equipe_placee'] = int(SESSION['morpion_placee_avancee'][0].split(',')[0])
        
        s = case_selectionnee[0]
        s = s.strip('()')
        ligne = int(s.split(',')[0])
        colonne = int(s.split(',')[1])
        id_morpion = SESSION['id_morpion_placee']
        id_equipe = SESSION['id_equipe_placee']
        
        # Récupérer les stats initiales du morpion
        morpion_info = None
        for m in SESSION['morpions']:
            if m[0] == id_morpion:
                morpion_info = m
                break
        
        if morpion_info:
            # morpion_info: (id_morpion, nom, image, vie, attaque, mana, reussite)
            morpion_stats = (morpion_info[3], morpion_info[4], morpion_info[5], morpion_info[6])
            succes = placer_morpion_avance(SESSION['CONNEXION'], grille_taille, ligne, colonne, 
                                           id_morpion, id_equipe, morpion_stats)
            
            if succes:
                SESSION['message_action'] = f"Morpion {morpion_info[1]} placé avec succès!"
                ajouter_journal(SESSION['CONNEXION'], last_partie_id, 
                              f"Placement d'un morpion par équipe {id_equipe} à ({ligne}, {colonne})")
            else:
                SESSION['message_action'] = "Placement échoué - case non disponible!"
        
        SESSION['nb_joueur_avancee'] = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))
        SESSION['cases_occupees_avancee'] = recuperer_cases_occupees_avancee(SESSION['CONNEXION'], grille_taille)
        SESSION['grille_avancee'] = get_grille_avancee(SESSION['CONNEXION'], grille_taille)
    
        
    
    # Action 3: ATTAQUE
    elif 'action' in POST and POST['action'][0].startswith('attaque'):
        coord_cible = POST['action'][0]
        s = coord_cible.strip('()')
        ligne_cible_s = s.split(',')[0]
        ligne_cible_t = int(ligne_cible_s[len(ligne_cible_s)-1])
        colonne_cible_s = s.split(',')[1]
        colonne_cible_t = int(colonne_cible_s[1])
        if 'gauche' in POST['action'][0]:
            ligne_cible = ligne_cible_t
            colonne_cible = colonne_cible_t - 1
        elif 'droite' in POST['action'][0]:
            ligne_cible = ligne_cible_t
            colonne_cible = colonne_cible_t + 1
        elif 'haut' in POST['action'][0]:
            ligne_cible = ligne_cible_t - 1
            colonne_cible = colonne_cible_t
        elif 'bas' in POST['action'][0]:
            ligne_cible = ligne_cible_t + 1
            colonne_cible = colonne_cible_t
        idx_att = int(ligne_cible_t * grille_taille + colonne_cible_t)
        attacker_cell = SESSION['grille_avancee'][idx_att]
        SESSION['attacker_cell'] = idx_att
        SESSION['morpion_selectionne'] = {
            'ligne': ligne_cible_t,
            'colonne': colonne_cible_t,
            'id_morpion': attacker_cell[2],
            'id_equipe': attacker_cell[3],
            'vie': attacker_cell[5],
            'attaque': attacker_cell[6],
            'mana': attacker_cell[7],
            'reussite': attacker_cell[8]
        }

        morpion_sel = SESSION['morpion_selectionne']
        succes, message = attaquer_morpion(
            SESSION['CONNEXION'], grille_taille,
            morpion_sel['ligne'], morpion_sel['colonne'],
            ligne_cible, colonne_cible,
            last_partie_id
        )
        ajouter_journal(SESSION['CONNEXION'], last_partie_id, 
                        f"Attaque d'un morpion par équipe {morpion_sel['id_equipe']} de ({morpion_sel['ligne']}, {morpion_sel['colonne']}) vers ({ligne_cible}, {colonne_cible})")
        SESSION['message_action'] = f"Attaque lancée sur la case ({ligne_cible}, {colonne_cible})"
        SESSION['resultat_attaque'] = message
        SESSION['morpion_selectionne'] = None
        SESSION['grille_avancee'] = get_grille_avancee(SESSION['CONNEXION'], grille_taille)
        SESSION['cases_occupees_avancee'] = recuperer_cases_occupees_avancee(SESSION['CONNEXION'], grille_taille)
    
  
    # Action 5: LANCER un sort
    elif 'action' in POST and (POST['action'][0].startswith('boule') or POST['action'][0].startswith('soin') or POST['action'][0].startswith('armageddon')):

        if POST['action'][0].startswith('boule'):
            type = 'boule_feu'
        elif POST['action'][0].startswith('soin'):
            type = 'soin'
        elif POST['action'][0].startswith('armageddon'):
            type = 'armageddon'
        
        coord_cible = POST['action'][0]
        s = coord_cible.strip('()')
        ligne_cible_s = s.split(',')[0]
        ligne_cible_t = int(ligne_cible_s[len(ligne_cible_s)-1])
        colonne_cible_s = s.split(',')[1]
        colonne_cible_t = int(colonne_cible_s[1])
        if 'soin' in POST['action'][0]:
            ligne_cible = ligne_cible_t
            colonne_cible = colonne_cible_t
        else:
            if 'gauche' in POST['action'][0]:
                ligne_cible = ligne_cible_t
                colonne_cible = colonne_cible_t - 1
            elif 'droite' in POST['action'][0]:
                ligne_cible = ligne_cible_t
                colonne_cible = colonne_cible_t + 1
            elif 'haut' in POST['action'][0]:
                ligne_cible = ligne_cible_t - 1
                colonne_cible = colonne_cible_t
            elif 'bas' in POST['action'][0]:
                ligne_cible = ligne_cible_t + 1
                colonne_cible = colonne_cible_t
            else:
                ligne_cible = ligne_cible_t
                colonne_cible = colonne_cible_t


        idx_att = int(ligne_cible_t * grille_taille + colonne_cible_t)
        attacker_cell = SESSION['grille_avancee'][idx_att]
        SESSION['attacker_cell'] = idx_att
        SESSION['morpion_selectionne'] = {
            'ligne': ligne_cible_t,
            'colonne': colonne_cible_t,
            'id_morpion': attacker_cell[2],
            'id_equipe': attacker_cell[3],
            'vie': attacker_cell[5],
            'attaque': attacker_cell[6],
            'mana': attacker_cell[7],
            'reussite': attacker_cell[8]
        }

        morpion_sel = SESSION['morpion_selectionne']
        succes, message = lancer_sort(
            SESSION['CONNEXION'], grille_taille,
            morpion_sel['ligne'], morpion_sel['colonne'],
            ligne_cible, colonne_cible,
            type, last_partie_id
        )
        ajouter_journal(SESSION['CONNEXION'], last_partie_id, 
                        f"Lancement d'un sort '{type}' par équipe {morpion_sel['id_equipe']} de ({morpion_sel['ligne']}, {morpion_sel['colonne']}) vers ({ligne_cible}, {colonne_cible})")
        SESSION['message_action'] = message
        SESSION['morpion_selectionne'] = None
        SESSION['sort_selectionne'] = None
        SESSION['grille_avancee'] = get_grille_avancee(SESSION['CONNEXION'], grille_taille)
        SESSION['cases_occupees_avancee'] = recuperer_cases_occupees_avancee(SESSION['CONNEXION'], grille_taille)
    
    # Mise à jour de la grille après chaque action
    SESSION['nb_joueur_avancee'] = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))

    if SESSION['grille_avancee']:
        for cell in SESSION['grille_avancee']:
            id_morpion_grille = cell[2]
            id_equipe_grille = cell[3]
            etat_cell = cell[4]
            if etat_cell == 'occupe' and id_morpion_grille is not None:
                for team in SESSION['tour_teams']:
                    if team['id'] == id_equipe_grille:
                        team['morpions'] = [m for m in team['morpions'] if m[0] != id_morpion_grille]
                        break
    SESSION['grille_avancee'] = get_grille_avancee(SESSION['CONNEXION'], grille_taille)
    # Vérifier les conditions de victoire après chaque action
    SESSION['eq_gagne'], SESSION['id_equipe_gagnante'] = verifier_victoire_avancee(SESSION['CONNEXION'], grille_taille, grille_taille)
    grille_pleine = verifier_grille_pleine_avancee(SESSION['CONNEXION'], grille_taille)
    nb_tours = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))
    SESSION['partie_finie'] = SESSION['eq_gagne'] or grille_pleine or (nb_tours >= int(cfg[0][3]))
    
    if SESSION['partie_finie'] and (nb_tours < int(cfg[0][3])):
        terminer_partie(SESSION['CONNEXION'], int(partie[0][0]), int(SESSION['id_equipe_gagnante']))
        print("Partie avancée terminée.")

    
