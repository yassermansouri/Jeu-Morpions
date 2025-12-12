from model.model import *
from logzero import logger
SESSION['message_config'] = ''
SESSION['morpions']=get_instances(SESSION['CONNEXION'], 'morpion')
# contrôleur pour la page de jeu (tour)
teams = []
# SESSION['test_morpion_placee'] = False

try:
    conn = None
    if 'SESSION' in globals() and SESSION.get('CONNEXION'):
        conn = SESSION['CONNEXION']

    # par défaut aucune équipe
    equipes = []
    grid_taille = None

    if conn:
        # récupérer le nombre d'instances 'partie' et considérer la dernière id = count
        cnt = count_instances(conn, 'partie') or []
        nb_parties = int(cnt[0][0]) if cnt and len(cnt) > 0 and cnt[0][0] is not None else 0

        if nb_parties > 0:
            last_partie_id = nb_parties
            partie = get_partie(conn, last_partie_id) or []
            if partie:
                # colonne id_config dans la table partie (id_partie, date_debut, date_fin, id_eq_gagnante, id_config)
                id_config = partie[0][4] if len(partie[0]) > 4 else None
                if id_config is not None:
                    cfg = get_config(conn, id_config) or []
                    if cfg and len(cfg[0]) > 1:
                        # config: id_config, taille, date_config, max_tours
                        grid_taille = cfg[0][1]

            # récupérer les équipes liées à cette dernière partie
            equipes = get_equipes_for_partie(conn, last_partie_id) or []

    # construire la structure teams en récupérant les morpions de chaque équipe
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
    logger.error("Erreur contrôleur tour: %s", e)
grille_taille = int(math.sqrt(grid_taille))
SESSION['cases_occupees'] = recuperer_cases_occupees(SESSION['CONNEXION'], grille_taille)
# if(grid_taille == 9):
#     SESSION['grill'] = [[] for i in range(1, 10)]
# elif(grid_taille == 16):
#     SESSION['grill'] = [[] for i in range(1, 17)]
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


SESSION['nb_joueur'] = count_occupees(SESSION['CONNEXION'], grille_taille)
SESSION['morpion_placee'] = []

SESSION['grille']=get_grille(SESSION['CONNEXION'], grille_taille)
SESSION['morpions']=get_instances(SESSION['CONNEXION'], 'morpion')
SESSION['eq_gagne'], SESSION['id_equipe_gagnante']= verifier_victoire(SESSION['CONNEXION'], grille_taille, grille_taille)

# Enlever les morpions qui sont sur la grille des tableaux teams
if SESSION['grille']:
    SESSION['taille_grille'] = grille_taille
    for cell in SESSION['grille']:  # cell = (ligne, colonne, id_morpion, id_equipe, etat)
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
grille_pleine = verifier_grille_pleine(SESSION['CONNEXION'], grille_taille)
nb_tours = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))
SESSION['partie_finie'] = SESSION['eq_gagne'] or grille_pleine or (nb_tours >= int(cfg[0][3]))

if SESSION['partie_finie'] and (nb_tours < int(cfg[0][3])):
        terminer_partie(SESSION['CONNEXION'], int(partie[0][0]), int(SESSION['id_equipe_gagnante']))
        print("Partie terminée.")

if POST and 'case' in POST and ('choix_equipe1' in POST or 'choix_equipe2' in POST):
    case_selectionnee=POST['case']
    SESSION['cases_occupees'].append(case_selectionnee)
    SESSION['morpion_placee'] = POST.get('choix_equipe1') or POST.get('choix_equipe2')
    SESSION['essaie']=case_selectionnee
    # SESSION['test_morpion_placee'] = True
    SESSION['id_morpion_placee'] = int(SESSION['morpion_placee'][0].split(',')[1])
    SESSION['id_equipe_placee'] = int(SESSION['morpion_placee'][0].split(',')[0])

    
    s = case_selectionnee[0]
    s = s.strip('()')
    ligne = int(s.split(',')[0])
    colonne = int(s.split(',')[1])
    id_morpion = SESSION['id_morpion_placee']
    id_equipe = SESSION['id_equipe_placee']
    placer_morpion(SESSION['CONNEXION'], grille_taille, ligne, colonne, id_morpion, id_equipe)
    SESSION['nb_joueur'] = count_occupees(SESSION['CONNEXION'], grille_taille)

    SESSION['cases_occupees'] = recuperer_cases_occupees(SESSION['CONNEXION'], grille_taille)
    SESSION['grille']=get_grille(SESSION['CONNEXION'], grille_taille)


    if SESSION['grille']:
        for cell in SESSION['grille']:  
            id_morpion_grille = cell[2]
            id_equipe_grille = cell[3]
            etat_cell = cell[4]
            if etat_cell == 'occupe' and id_morpion_grille is not None:
                for team in SESSION['tour_teams']:
                    if team['id'] == id_equipe_grille:
                        team['morpions'] = [m for m in team['morpions'] if m[0] != id_morpion_grille]
                        break
    
    ajouter_journal(SESSION['CONNEXION'], last_partie_id, f"Placement d'un morpion par {SESSION['id_equipe_placee']} à ({ligne}, {colonne})")
    SESSION['eq_gagne'], SESSION['id_equipe_gagnante']= verifier_victoire(SESSION['CONNEXION'], grille_taille, grille_taille)
    grille_pleine = verifier_grille_pleine(SESSION['CONNEXION'], grille_taille)
    nb_tours = get_tour_actuel(SESSION['CONNEXION'], int(partie[0][0]))
    SESSION['partie_finie'] = SESSION['eq_gagne'] or grille_pleine or (nb_tours >= int(cfg[0][3]))
    if SESSION['partie_finie'] and (nb_tours < int(cfg[0][3])):
        terminer_partie(SESSION['CONNEXION'], int(partie[0][0]), int(SESSION['id_equipe_gagnante']))
        print("Partie terminée.")
    POST.clear()


# coleur: equipe['2']