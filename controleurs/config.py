from model.model import *
SESSION['equipe'] = get_instances(SESSION['CONNEXION'], 'equipe')

if POST:
    taille_grille = POST['taille'][0]
    max_tours = POST['max_tours'][0]
    equipe1 = POST['equipe1'][0]
    equipe2 = POST['equipe2'][0]
    SESSION['message_config'] = creer_partie(SESSION['CONNEXION'], taille_grille, max_tours, equipe1, equipe2)

