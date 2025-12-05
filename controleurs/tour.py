from model.model import (
    count_instances,
    get_partie,
    get_equipes_for_partie,
    get_morpions_for_equipe,
    get_config
)
from logzero import logger
SESSION['message_config'] = ''
# contrôleur pour la page de jeu (tour)
teams = []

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

if POST:
    SESSION['print']=POST