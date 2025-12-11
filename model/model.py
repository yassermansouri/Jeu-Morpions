import psycopg
from psycopg import sql
from logzero import logger
from datetime import datetime
import math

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



def terminer_partie(connexion, id_partie, id_eq_gagnante, grille_taille):
    """
    Termine une partie en mettant à jour la date de fin et l'équipe gagnante.
    Réinitialise également la grille.
    """
    try:
        date_fin = datetime.now()
        
        # Mettre à jour la partie
        query = sql.SQL('''
            UPDATE partie
            SET date_fin = %s, id_eq_gagnante = %s
            WHERE id_partie = %s;
        ''')
        result = execute_other_query(connexion, query, [date_fin, id_eq_gagnante, id_partie])
        
        # Réinitialiser la grille
        reinitialiser_grille(connexion, grille_taille)
        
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