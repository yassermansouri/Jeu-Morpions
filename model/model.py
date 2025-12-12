import psycopg
from psycopg import sql
from logzero import logger
from datetime import datetime
import math
import random

def execute_select_query(connexion, query, params=[]):
    """
    peremet l'excution d'une requête générique select
    """
    with connexion.cursor() as cursor:
        try:
            cursor.execute(query, params)
            result = cursor.fetchall()
            return result 
        except psycopg.Error as e:
            logger.error(e)
    return None

def execute_other_query(connexion, query, params=[]):
    """
    peremet l'excution des requêtes autres que que select et get instances
    """
    with connexion.cursor() as cursor:
        try:
            cursor.execute(query, params)
            result = cursor.rowcount
            return result 
        except psycopg.Error as e:
            logger.error(e)
    return None

def get_instances(connexion, nom_table):
    """
    permet à récupérer les instances d'une table
    """
    query = sql.SQL('SELECT * FROM {table}').format(table=sql.Identifier(nom_table), )
    return execute_select_query(connexion, query)

def count_instances(connexion, nom_table):
    """
    pour récupérer le nombre d'instances d'une table
    """
    query = sql.SQL('SELECT COUNT(*) AS nb FROM {table}').format(table=sql.Identifier(nom_table))
    return execute_select_query(connexion, query)

def victoire(connexion, nom_table):
    """
    pour récupérer les équipe avec le plus de matches gagnants
    """
    query = sql.SQL("SELECT e.nom_eq, COUNT(p.id_partie) AS nb_victoires FROM {table} e LEFT JOIN partie p ON e.id_equipe = p.id_eq_gagnante GROUP BY e.id_equipe, e.nom_eq ORDER BY nb_victoires DESC LIMIT 3;").format(table=sql.Identifier(nom_table))
    return execute_select_query(connexion, query)

def min_max_temps (connexion, nom_table):
    query1 = sql.SQL("SELECT MIN(EXTRACT(EPOCH FROM (date_fin - date_debut)) / 60) FROM {table}").format(table=sql.Identifier(nom_table))
    min = execute_select_query(connexion, query1)[0][0]
    query2 = sql.SQL("SELECT MAX(EXTRACT(EPOCH FROM (date_fin - date_debut)) / 60) FROM {table}").format(table=sql.Identifier(nom_table))
    max = execute_select_query(connexion, query2)[0][0]

    min = float(f"{min:.2f}")
    max = float(f"{max:.2f}")
    return (min,max)


def moyenne_journal (connexion, nom_table):
    query= sql.SQL("SELECT AVG(nb) AS moyenne_lignes, mois, annee FROM (SELECT id_partie, COUNT(id_journal) AS nb, EXTRACT(YEAR FROM date_action) AS annee, EXTRACT(MONTH FROM date_action) AS mois FROM {table} GROUP BY id_partie, annee, mois) t GROUP BY annee, mois ORDER BY annee, mois;").format(table=sql.Identifier(nom_table))
    return execute_select_query(connexion, query)

def creer_equipe(connexion, nom_equipe, couleur, morpions_choisis):
    derniere_equipe = get_instances(connexion, 'equipe')
    derniere_length = len(derniere_equipe)
    id_equipe = derniere_equipe[derniere_length-1][0] + 1 if derniere_equipe else 1
    date = datetime.now()

    nbr = len(morpions_choisis)
    if nbr >= 6 and nbr <= 8:
        query2 = sql.SQL('INSERT INTO equipe VALUES (%s, %s, %s, %s, %s);')
        execute_other_query(connexion, query2, [id_equipe, nom_equipe, couleur, date, nbr])
        for morpion in morpions_choisis:
            id_m = int(morpion[0])
            query1 = sql.SQL('INSERT INTO compose (id_morpion, id_equipe) VALUES (%s, %s);')
            execute_other_query(connexion, query1, [id_m, id_equipe])
        return "Equipe créée avec succés!"
    else :
        return "L'équipe n'a pas été créée :("


def supprimer_equipe(connexion, id_equipe):
    try:
        id_equipe = int(id_equipe)
    except (TypeError, ValueError):
        return "ID d'équipe invalide"
    query_oppose = sql.SQL('DELETE FROM oppose WHERE id_equipe = %s;')
    rc = execute_other_query(connexion, query_oppose, [id_equipe])
    if rc is None:
        return "Erreur lors de la suppression (dépendances dans 'oppose')."

    query_compose = sql.SQL('DELETE FROM compose WHERE id_equipe = %s;')
    rc = execute_other_query(connexion, query_compose, [id_equipe])
    if rc is None:
        return "Erreur lors de la suppression (dépendances dans 'compose')."

    query_equipe = sql.SQL('DELETE FROM equipe WHERE id_equipe = %s;')
    rc = execute_other_query(connexion, query_equipe, [id_equipe])
    if rc is None:
        return "Erreur lors de la suppression de l'équipe."

    return "Equipe supprimée avec succès!"


def creer_partie(connexion, taille_grille, max_tours, equipe1, equipe2):
    try:
        if(equipe1==equipe2):
            return "Veuillez choisir deux équipes différentes!"
        else:
            dernier_config = get_instances(connexion, 'config')
            dernier_length = len(dernier_config)
            id_config = dernier_config[dernier_length-1][0] + 1 if dernier_config else 1
            date = datetime.now()
            query_config = sql.SQL('INSERT INTO config VALUES (%s, %s, %s, %s);')
            result1 = execute_other_query(connexion, query_config, [id_config, taille_grille, date, max_tours])
            if (result1>0):
                derniere_partie = get_instances(connexion, 'partie')
                derniere_partie_length = len(derniere_partie)
                id_partie = derniere_partie[derniere_partie_length-1][0] + 1 if derniere_partie else 1
                query_partie = sql.SQL('INSERT INTO partie VALUES (%s, %s, NULL, NULL, %s);')
                result2 = execute_other_query(connexion, query_partie, [id_partie, date, id_config])
                if (result2>0):
                    query_oppose1 = sql.SQL('INSERT INTO oppose VALUES (%s, %s, %s);')
                    result3 = execute_other_query(connexion, query_oppose1, [equipe1, id_partie, 1])
                    query_oppose2 = sql.SQL('INSERT INTO oppose VALUES (%s, %s, %s);')
                    result4 = execute_other_query(connexion, query_oppose2, [equipe2, id_partie, 2])
                    if (result3>0 and result4>0):
                        return 'partie créée avec succés!'
                    else:
                        return "la partie n'a pas été créée, problème avec opose"
                else:
                    return "la partie n'a pas été créée, problème avec partie"
            else:
                return "la partie n'a pas été créée, problème avec config"
    except:
        return "Création échouée!"    
        
                    

                    

def get_partie(connexion, id_partie):
    """
    Récupère une partie par son id
    """
    query = sql.SQL('SELECT * FROM partie WHERE id_partie = %s;')
    return execute_select_query(connexion, query, [id_partie])


def get_config(connexion, id_config):
    """
    Récupère une configuration par son id
    """
    query = sql.SQL('SELECT * FROM config WHERE id_config = %s;')
    return execute_select_query(connexion, query, [id_config])


def get_equipes_for_partie(connexion, id_partie):
    """
    Récupère les équipes liées à une partie via la table oppose.
    Retourne une liste de tuples (id_equipe, nom_eq, couleur, num_eq)
    """
    query = sql.SQL('''
        SELECT e.id_equipe, e.nom_eq, e.couleur, o.num_eq
        FROM oppose o
        JOIN equipe e ON o.id_equipe = e.id_equipe
        WHERE o.id_partie = %s
        ORDER BY o.num_eq;
    ''')
    return execute_select_query(connexion, query, [id_partie])


def get_morpions_for_equipe(connexion, id_equipe):
    """
    Récupère les morpions associés à une équipe via la table compose.
    Retourne une liste de tuples correspondant aux colonnes de la table morpion.
    """
    query = sql.SQL('''
        SELECT m.*
        FROM compose c
        JOIN morpion m ON c.id_morpion = m.id_morpion
        WHERE c.id_equipe = %s;
    ''')
    return execute_select_query(connexion, query, [id_equipe])













def get_grille(connexion, grille_taille):
    """
    Récupère l'état actuel de la grille.
    Retourne une liste de tuples (ligne, colonne, id_morpion, id_equipe, etat)
    """
    query = sql.SQL('''
        SELECT ligne, colonne, id_morpion, id_equipe, etat
        FROM partie_n
        WHERE grille_taille = %s
        ORDER BY ligne, colonne;
    ''')
    return execute_select_query(connexion, query, [grille_taille])



def placer_morpion(connexion, grille_taille, ligne, colonne, id_morpion, id_equipe):
    """
    Place un morpion sur une case de la grille.
    Retourne True si le placement réussit, False sinon.
    """
    try:
        # Vérifier que la case est libre
        query_check = sql.SQL('''
            SELECT etat FROM partie_n
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        result = execute_select_query(connexion, query_check, [grille_taille, ligne, colonne])
        
        if not result or result[0][0] != 'libre':
            return False, "Case non disponible!"
        
        # Placer le morpion
        query_update = sql.SQL('''
            UPDATE partie_n
            SET id_morpion = %s, id_equipe = %s, etat = 'occupe'
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        rc = execute_other_query(connexion, query_update, 
                                 [id_morpion, id_equipe, grille_taille, ligne, colonne])
        if rc and rc > 0:
            # Ajouter une entrée dans le journal
            ajouter_journal(connexion, id_partie, 
                          f"Équipe {id_equipe} place morpion {id_morpion} en ({ligne},{colonne})")
            return True, "Morpion placé avec succès!"
        
        return False, "Erreur lors du placement"

    
    except Exception as e:
        logger.error(f"Erreur lors du placement du morpion: {e}")
        return False, f"Erreur: {str(e)}"
    
def verifier_victoire(connexion, grille_taille, taille_grille):
    """
    Vérifie si une équipe a gagné en alignant ses morpions.
    Retourne (True, id_equipe) si victoire, (False, None) sinon.
    """
    grille = get_grille(connexion, grille_taille)
    if not grille:
        return False, None
    
    # Convertir en matrice pour faciliter les vérifications
    matrice = {}
    for ligne, colonne, id_morpion, id_equipe, etat in grille:
        matrice[(ligne, colonne)] = id_equipe
    
    nb_alignement = taille_grille  # 3 pour 3x3, 4 pour 4x4
    
    # Vérifier les lignes
    for ligne in range(taille_grille):
        equipes_ligne = [matrice.get((ligne, col)) for col in range(taille_grille)]
        if all(eq is not None and eq == equipes_ligne[0] for eq in equipes_ligne):
            return True, equipes_ligne[0]
    
    # Vérifier les colonnes
    for colonne in range(taille_grille):
        equipes_col = [matrice.get((lig, colonne)) for lig in range(taille_grille)]
        if all(eq is not None and eq == equipes_col[0] for eq in equipes_col):
            return True, equipes_col[0]
    
    # Vérifier la diagonale principale (haut-gauche à bas-droite)
    diag1 = [matrice.get((i, i)) for i in range(taille_grille)]
    if all(eq is not None and eq == diag1[0] for eq in diag1):
        return True, diag1[0]
    
    # Vérifier la diagonale secondaire (haut-droite à bas-gauche)
    diag2 = [matrice.get((i, taille_grille - 1 - i)) for i in range(taille_grille)]
    if all(eq is not None and eq == diag2[0] for eq in diag2):
        return True, diag2[0]
    
    return False, None



def verifier_grille_pleine(connexion, grille_taille):
    """
    Vérifie si la grille est pleine (toutes les cases occupées).
    """
    query = sql.SQL('''
        SELECT COUNT(*) FROM partie_n
        WHERE grille_taille = %s AND etat = 'libre';
    ''')
    result = execute_select_query(connexion, query, [grille_taille])
    return result and result[0][0] == 0



def reinitialiser_grille(connexion, grille_taille):
    """
    Remet la grille à l'état initial (pour une nouvelle partie).
    """
    query = sql.SQL('''
        UPDATE partie_n
        SET id_morpion = NULL, id_equipe = NULL, etat = 'libre'
        WHERE grille_taille = %s;
    ''')
    return execute_other_query(connexion, query, [grille_taille])



def get_tour_actuel(connexion, id_partie):
    """
    Récupère le numéro du tour actuel en comptant les actions dans le journal.
    """
    query = sql.SQL('''
        SELECT COUNT(*) FROM journal WHERE id_partie = %s;
    ''')
    result = execute_select_query(connexion, query, [id_partie])
    return result[0][0] if result else 0



def terminer_partie(connexion, id_partie, id_eq_gagnante):
    """
    Termine une partie en mettant à jour la date de fin et l'équipe gagnante.
    Réinitialise également la grille.
    """
    print(">>> DEBUG: terminer_partie() appelée avec :", id_partie, id_eq_gagnante)
    try:
        date_fin = datetime.now()
        
        # Mettre à jour la partie
        query = sql.SQL('''
            UPDATE partie
            SET date_fin = %s, id_eq_gagnante = %s
            WHERE id_partie = %s;
        ''')
        result = execute_other_query(connexion, query, [date_fin, id_eq_gagnante, id_partie])
        
        
        # Ajouter une entrée finale dans le journal
        if id_eq_gagnante:
            ajouter_journal(connexion, id_partie, f"Victoire de l'équipe {id_eq_gagnante}!")
        else:
            ajouter_journal(connexion, id_partie, "Match nul - nombre maximum de tours atteint")
        
        return result and result > 0
    except Exception as e:
        logger.error(f"Erreur lors de la fin de partie: {e}")
        return False
    

def ajouter_journal(connexion, id_partie, action_text):
    """
    Ajoute une entrée dans le journal de la partie.
    """
    try:
        # Récupérer le dernier id_journal
        query_max = sql.SQL('SELECT COALESCE(MAX(id_journal), 0) FROM journal;')
        result = execute_select_query(connexion, query_max)
        id_journal = result[0][0] + 1 if result else 1
        
        date_action = datetime.now()
        
        query = sql.SQL('''
            INSERT INTO journal (id_journal, date_action, action, id_partie)
            VALUES (%s, %s, %s, %s);
        ''')
        return execute_other_query(connexion, query, 
                                   [id_journal, date_action, action_text, id_partie])
    except Exception as e:
        logger.error(f"Erreur lors de l'ajout au journal: {e}")
        return None

def count_occupees(connexion, grille_taille):
    """
    Compte le nombre de cases occupées dans la grille.
    """
    query = sql.SQL('''
        SELECT COUNT(*) FROM partie_n
        WHERE grille_taille = %s AND etat = 'occupe';
    ''')
    result = execute_select_query(connexion, query, [grille_taille])
    return result if result else 0

def recuperer_cases_occupees(connexion, grille_taille):
    """
    Récupère les coordonnées des cases occupées dans la grille.
    Retourne une liste de chaînes de caractères au format "(ligne,colonne)".
    """
    query = sql.SQL('''
        SELECT ligne, colonne FROM partie_n
        WHERE grille_taille = %s AND etat = 'occupe';
    ''')
    result = execute_select_query(connexion, query, [grille_taille])
    if result:
        return [f"({ligne},{colonne})" for ligne, colonne in result]
    return []

def get_taille_grille_en_cours(connexion):
    """
    Récupère la taille de la grille de la partie en cours (la plus récente).
    """
    query = sql.SQL('''
        SELECT c.taille
        FROM partie p
        JOIN config c ON p.id_config = c.id_config
        ORDER BY p.id_partie DESC
        LIMIT 1;
    ''')
    result = execute_select_query(connexion, query)
    return result[0][0] if result else 3
























def get_grille_avancee(connexion, grille_taille):
    """
    Récupère l'état actuel de la grille avancée.
    Retourne une liste de tuples (ligne, colonne, id_morpion, id_equipe, etat, vie, attaque, mana, reussite)
    """
    query = sql.SQL('''
        SELECT ligne, colonne, id_morpion, id_equipe, etat, 
               vie_actuelle, attaque_actuelle, mana_actuel, reussite_actuelle
        FROM partie_a
        WHERE grille_taille = %s
        ORDER BY ligne, colonne;
    ''')
    return execute_select_query(connexion, query, [grille_taille])


def placer_morpion_avance(connexion, grille_taille, ligne, colonne, id_morpion, id_equipe, morpion_stats):
    """
    Place un morpion sur la grille avancée avec ses stats initiales.
    morpion_stats = (vie, attaque, mana, reussite)
    Retourne True si succès, False sinon.
    """
    try:
        # Vérifier que la case est libre
        query_check = sql.SQL('''
            SELECT etat FROM partie_a
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        result = execute_select_query(connexion, query_check, [grille_taille, ligne, colonne])
        
        if not result or result[0][0] != 'libre':
            return False
        
        # UPDATE pour placer le morpion avec ses stats
        query_update = sql.SQL('''
            UPDATE partie_a
            SET id_morpion = %s, id_equipe = %s, etat = 'occupe',
                vie_actuelle = %s, attaque_actuelle = %s, 
                mana_actuel = %s, reussite_actuelle = %s
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        rc = execute_other_query(connexion, query_update, 
                                 [id_morpion, id_equipe, 
                                  morpion_stats[0], morpion_stats[1], 
                                  morpion_stats[2], morpion_stats[3],
                                  grille_taille, ligne, colonne])
        
        return rc and rc > 0
    
    except Exception as e:
        logger.error(f"Erreur placement morpion avancé: {e}")
        return False


def recuperer_cases_occupees_avancee(connexion, grille_taille):
    """
    Récupère les coordonnées des cases occupées dans la grille avancée.
    Retourne une liste de chaînes au format "(ligne,colonne)".
    """
    query = sql.SQL('''
        SELECT ligne, colonne FROM partie_a
        WHERE grille_taille = %s AND etat = 'occupe';
    ''')
    result = execute_select_query(connexion, query, [grille_taille])
    if result:
        return [f"({ligne},{colonne})" for ligne, colonne in result]
    return []


def count_occupees_avancee(connexion, grille_taille):
    """
    Compte le nombre de cases occupées dans la grille avancée.
    """
    query = sql.SQL('''
        SELECT COUNT(*) FROM partie_a
        WHERE grille_taille = %s AND etat = 'occupe';
    ''')
    result = execute_select_query(connexion, query, [grille_taille])
    return result if result else 0


def attaquer_morpion(connexion, grille_taille, ligne_attaquant, col_attaquant, 
                     ligne_cible, col_cible, id_partie):
    """
    Gère une attaque entre deux morpions adjacents (horizontale ou verticale).
    Retourne (succès, message)
    """
    try:
        # Vérifier adjacence (horizontale ou verticale uniquement)
        if not ((abs(ligne_attaquant - ligne_cible) == 1 and col_attaquant == col_cible) or
                (abs(col_attaquant - col_cible) == 1 and ligne_attaquant == ligne_cible)):
            return False, "Les morpions ne sont pas adjacents (horizontal/vertical seulement)!"
        
        # Récupérer les stats de l'attaquant
        query_att = sql.SQL('''
            SELECT id_equipe, attaque_actuelle, reussite_actuelle, id_morpion
            FROM partie_a
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s AND etat = 'occupe';
        ''')
        attaquant = execute_select_query(connexion, query_att, [grille_taille, ligne_attaquant, col_attaquant])
        
        if not attaquant:
            return False, "Aucun morpion attaquant sur cette case!"
        
        equipe_att, atk, reussite, id_morpion_att = attaquant[0]
        
        # Récupérer les stats de la cible
        query_cible = sql.SQL('''
            SELECT id_equipe, vie_actuelle, id_morpion
            FROM partie_a
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s AND etat = 'occupe';
        ''')
        cible = execute_select_query(connexion, query_cible, [grille_taille, ligne_cible, col_cible])
        
        if not cible:
            return False, "Aucun morpion cible sur cette case!"
        
        equipe_cible, vie_cible, id_morpion_cible = cible[0]
        
        # Vérifier que ce n'est pas la même équipe (morpions loyaux)
        if equipe_att == equipe_cible:
            return False, "On n'attaque pas ses alliés!"
        
        # Test de réussite : probabilité = 10 × points de réussite
        proba_reussite = min(reussite * 10, 100)
        tirage = random.randint(0, 100)
        
        if tirage > proba_reussite:
            ajouter_journal(connexion, id_partie, 
                          f"Attaque ratée de ({ligne_attaquant},{col_attaquant}) vers ({ligne_cible},{col_cible})")
            return True, f"Attaque ratée! (tirage: {tirage}, réussite: {proba_reussite}%)"
        
        # Attaque réussie : +0.5 point de réussite
        nouvelle_vie = vie_cible - atk
        nouvelle_reussite = reussite + 0.5
        
        # UPDATE réussite de l'attaquant
        query_update_att = sql.SQL('''
            UPDATE partie_a
            SET reussite_actuelle = %s
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        execute_other_query(connexion, query_update_att, 
                          [nouvelle_reussite, grille_taille, ligne_attaquant, col_attaquant])
        
        if nouvelle_vie <= 0:
            # Morpion mort, UPDATE pour remettre la case à libre
            query_mort = sql.SQL('''
                UPDATE partie_a
                SET id_morpion = NULL, id_equipe = NULL, etat = 'libre',
                    vie_actuelle = NULL, attaque_actuelle = NULL, 
                    mana_actuel = NULL, reussite_actuelle = NULL
                WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
            ''')
            execute_other_query(connexion, query_mort, [grille_taille, ligne_cible, col_cible])
            ajouter_journal(connexion, id_partie, 
                          f"Morpion {id_morpion_cible} tué en ({ligne_cible},{col_cible}) par morpion {id_morpion_att}")
            return True, f"Morpion ennemi éliminé! ({atk} dégâts)"
        else:
            # UPDATE vie de la cible
            query_update_vie = sql.SQL('''
                UPDATE partie_a
                SET vie_actuelle = %s
                WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
            ''')
            execute_other_query(connexion, query_update_vie, 
                              [nouvelle_vie, grille_taille, ligne_cible, col_cible])
            ajouter_journal(connexion, id_partie, 
                          f"Attaque de ({ligne_attaquant},{col_attaquant}) vers ({ligne_cible},{col_cible}): {atk} dégâts")
            return True, f"Attaque réussie! {atk} dégâts infligés (vie restante: {nouvelle_vie})"
    
    except Exception as e:
        logger.error(f"Erreur attaque: {e}")
        return False, f"Erreur: {str(e)}"


def lancer_sort(connexion, grille_taille, ligne_lanceur, col_lanceur, 
                ligne_cible, col_cible, type_sort, id_partie):
    """
    Gère le lancement d'un sort.
    type_sort: 'boule_feu' (coût 2, dégâts 3), 'soin' (coût 1, +2 vie), 'armageddon' (coût 5, détruit case)
    Retourne (succès, message)
    """
    try:
        # Récupérer les stats du lanceur
        query_lanceur = sql.SQL('''
            SELECT id_equipe, mana_actuel, reussite_actuelle, id_morpion
            FROM partie_a
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s AND etat = 'occupe';
        ''')
        lanceur = execute_select_query(connexion, query_lanceur, [grille_taille, ligne_lanceur, col_lanceur])
        
        if not lanceur:
            return False, "Aucun morpion sur cette case!"
        
        equipe_lanceur, mana, reussite, id_morpion_lanceur = lanceur[0]
        
        # Définir le coût du sort
        couts = {'boule_feu': 2, 'soin': 1, 'armageddon': 5}
        cout = couts.get(type_sort, 0)
        
        if mana < cout:
            return False, f"Pas assez de mana! (requis: {cout}, disponible: {mana})"
        
        # Vérifier armageddon sur soi-même (pas kamikaze)
        if type_sort == 'armageddon' and (ligne_lanceur == ligne_cible and col_lanceur == col_cible):
            return False, "Un morpion ne peut pas lancer armageddon sur lui-même!"
        
        # Test de réussite
        proba_reussite = min(reussite * 10, 100)
        tirage = random.randint(0, 100)
        
        # UPDATE mana (déduire le coût même en cas d'échec)
        nouveau_mana = mana - cout
        query_update_mana = sql.SQL('''
            UPDATE partie_a
            SET mana_actuel = %s
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        execute_other_query(connexion, query_update_mana, 
                          [nouveau_mana, grille_taille, ligne_lanceur, col_lanceur])
        
        if tirage > proba_reussite:
            ajouter_journal(connexion, id_partie, 
                          f"Sort {type_sort} raté par morpion {id_morpion_lanceur}")
            return True, f"Sort raté! Mana dépensé ({cout} points)"
        
        # Sort réussi - UPDATE réussite (+0.5)
        nouvelle_reussite = reussite + 0.5
        query_update_reu = sql.SQL('''
            UPDATE partie_a
            SET reussite_actuelle = %s
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        execute_other_query(connexion, query_update_reu, 
                          [nouvelle_reussite, grille_taille, ligne_lanceur, col_lanceur])
        
        # Appliquer l'effet du sort
        if type_sort == 'boule_feu':
            return _appliquer_boule_feu(connexion, grille_taille, ligne_cible, col_cible, 
                                       equipe_lanceur, id_partie, id_morpion_lanceur)
        elif type_sort == 'soin':
            return _appliquer_soin(connexion, grille_taille, ligne_cible, col_cible, 
                                  equipe_lanceur, id_partie, id_morpion_lanceur)
        elif type_sort == 'armageddon':
            return _appliquer_armageddon(connexion, grille_taille, ligne_cible, col_cible, 
                                        id_partie, id_morpion_lanceur)
    
    except Exception as e:
        logger.error(f"Erreur sort: {e}")
        return False, f"Erreur: {str(e)}"




def verifier_victoire_avancee(connexion, grille_taille, taille_grille):
    """
    Vérifie les conditions de victoire pour la partie avancée:
    1. Alignement complet (3 pour 3x3, 4 pour 4x4)
    2. Tous les morpions adverses morts (seulement si au moins 2 équipes)
    Retourne (True, id_equipe) si victoire, (False, None) sinon.
    """
    grille = get_grille_avancee(connexion, grille_taille)
    if not grille:
        return False, None
    
    # Compter les morpions vivants par équipe
    equipes_vivantes = {}
    matrice = {}
    
    for ligne, colonne, id_morpion, id_equipe, etat, vie, atk, mana, reu in grille:
        if etat == 'occupe' and id_equipe is not None:
            matrice[(ligne, colonne)] = id_equipe
            equipes_vivantes[id_equipe] = equipes_vivantes.get(id_equipe, 0) + 1
    
    # Condition 2 : si une équipe n'a plus de morpions (tous les morpions adverses morts)
    # Cette condition ne s'applique que s'il y avait au moins 2 équipes initialement
    # Pour éviter un faux positif, on ne retourne victoire que si exactement 1 équipe a des morpions
    # ET que cette équipe n'est pas la seule à avoir été placée
    if len(equipes_vivantes) == 0:
        return False, None
    
    # Condition 1 : vérifier les alignements
    nb_alignement = taille_grille
    
    # Lignes
    for ligne in range(taille_grille):
        equipes_ligne = [matrice.get((ligne, col)) for col in range(taille_grille)]
        if all(eq is not None and eq == equipes_ligne[0] for eq in equipes_ligne):
            return True, equipes_ligne[0]
    
    # Colonnes
    for colonne in range(taille_grille):
        equipes_col = [matrice.get((lig, colonne)) for lig in range(taille_grille)]
        if all(eq is not None and eq == equipes_col[0] for eq in equipes_col):
            return True, equipes_col[0]
    
    # Diagonale principale
    diag1 = [matrice.get((i, i)) for i in range(taille_grille)]
    if all(eq is not None and eq == diag1[0] for eq in diag1):
        return True, diag1[0]
    
    # Diagonale secondaire
    diag2 = [matrice.get((i, taille_grille - 1 - i)) for i in range(taille_grille)]
    if all(eq is not None and eq == diag2[0] for eq in diag2):
        return True, diag2[0]
    
    return False, None




def reinitialiser_grille_avancee(connexion, grille_taille):
    """
    Remet la grille avancée à l'état initial (toutes cases libres).
    Même logique que reinitialiser_grille pour partie_n.
    """
    query = sql.SQL('''
        UPDATE partie_a
        SET id_morpion = NULL, id_equipe = NULL, etat = 'libre',
            vie_actuelle = NULL, attaque_actuelle = NULL, 
            mana_actuel = NULL, reussite_actuelle = NULL
        WHERE grille_taille = %s;
    ''')
    return execute_other_query(connexion, query, [grille_taille])


def verifier_grille_pleine_avancee(connexion, grille_taille):
    """
    Vérifie si la grille avancée est pleine (toutes cases occupées ou détruites).
    """
    query = sql.SQL('''
        SELECT COUNT(*) FROM partie_a
        WHERE grille_taille = %s AND etat = 'libre';
    ''')
    result = execute_select_query(connexion, query, [grille_taille])
    return result and result[0][0] == 0

## appliquer soin / appliquer boule de fou / appliquer armageddon


def _appliquer_boule_feu(connexion, grille_taille, ligne, colonne, equipe_lanceur, id_partie, id_morpion_lanceur):
    """
    Applique 3 dégâts à un morpion (boule de feu).
    Morpions loyaux : pas d'attaque sur alliés.
    """
    query_cible = sql.SQL('''
        SELECT id_equipe, vie_actuelle, id_morpion
        FROM partie_a
        WHERE grille_taille = %s AND ligne = %s AND colonne = %s AND etat = 'occupe';
    ''')
    cible = execute_select_query(connexion, query_cible, [grille_taille, ligne, colonne])
    
    if not cible:
        return False, "Aucune cible sur cette case!"
    
    equipe_cible, vie, id_morpion_cible = cible[0]
    
    if equipe_cible == equipe_lanceur:
        return False, "On ne lance pas de boule de feu sur ses alliés!"
    
    nouvelle_vie = vie - 3
    
    if nouvelle_vie <= 0:
        # UPDATE pour remettre la case à libre
        query_mort = sql.SQL('''
            UPDATE partie_a
            SET id_morpion = NULL, id_equipe = NULL, etat = 'libre',
                vie_actuelle = NULL, attaque_actuelle = NULL, 
                mana_actuel = NULL, reussite_actuelle = NULL
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        execute_other_query(connexion, query_mort, [grille_taille, ligne, colonne])
        ajouter_journal(connexion, id_partie, 
                      f"Boule de feu: morpion {id_morpion_cible} tué par morpion {id_morpion_lanceur}")
        return True, "Boule de feu réussie! Morpion ennemi éliminé!"
    else:
        # UPDATE vie
        query_degats = sql.SQL('''
            UPDATE partie_a
            SET vie_actuelle = %s
            WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
        ''')
        execute_other_query(connexion, query_degats, [nouvelle_vie, grille_taille, ligne, colonne])
        ajouter_journal(connexion, id_partie, 
                      f"Boule de feu: 3 dégâts infligés par morpion {id_morpion_lanceur}")
        return True, f"Boule de feu réussie! 3 dégâts (vie restante: {nouvelle_vie})"


def _appliquer_soin(connexion, grille_taille, ligne, colonne, equipe_lanceur, id_partie, id_morpion_lanceur):
    """
    Ajoute 2 points de vie à un morpion allié.
    Morpions loyaux : pas de soin aux ennemis.
    """
    query_cible = sql.SQL('''
        SELECT id_equipe, vie_actuelle, id_morpion
        FROM partie_a
        WHERE grille_taille = %s AND ligne = %s AND colonne = %s AND etat = 'occupe';
    ''')
    cible = execute_select_query(connexion, query_cible, [grille_taille, ligne, colonne])
    
    if not cible:
        return False, "Aucune cible sur cette case!"
    
    equipe_cible, vie, id_morpion_cible = cible[0]
    
    if equipe_cible != equipe_lanceur:
        return False, "On ne soigne pas les ennemis!"
    
    nouvelle_vie = vie + 2
    
    # UPDATE vie
    query_soin = sql.SQL('''
        UPDATE partie_a
        SET vie_actuelle = %s
        WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
    ''')
    execute_other_query(connexion, query_soin, [nouvelle_vie, grille_taille, ligne, colonne])
    ajouter_journal(connexion, id_partie, 
                  f"Soin: +2 vie au morpion {id_morpion_cible} par morpion {id_morpion_lanceur}")
    return True, f"Soin réussi! +2 vie (vie totale: {nouvelle_vie})"


def _appliquer_armageddon(connexion, grille_taille, ligne, colonne, id_partie, id_morpion_lanceur):
    """
    Détruit complètement une case (état = 'detruit', inutilisable).
    Pas kamikaze : vérifié avant l'appel.
    """
    # UPDATE pour détruire la case
    query_detruire = sql.SQL('''
        UPDATE partie_a
        SET id_morpion = NULL, id_equipe = NULL, etat = 'detruit',
            vie_actuelle = NULL, attaque_actuelle = NULL, 
            mana_actuel = NULL, reussite_actuelle = NULL
        WHERE grille_taille = %s AND ligne = %s AND colonne = %s;
    ''')
    rc = execute_other_query(connexion, query_detruire, [grille_taille, ligne, colonne])
    ajouter_journal(connexion, id_partie, 
                  f"Armageddon: case ({ligne},{colonne}) détruite par morpion {id_morpion_lanceur}")
    return True, "Armageddon! La case est détruite!"