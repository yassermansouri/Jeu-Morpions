from model.model import *
from logzero import logger

SESSION['morpions'] = get_instances(SESSION['CONNEXION'], 'morpion')

if POST:
    morpions_ids = POST.get('morpions_choisis', [])
    if not isinstance(morpions_ids, list):
        morpions_ids = [morpions_ids]
    morpions_choisis = [m for m in SESSION['morpions'] if str(m[0]) in morpions_ids]

    nom_eq = POST.get('nom_equipe', [None])[0]
    couleur_eq = POST.get('couleur_equipe', [None])[0]
    
    SESSION['message'] = creer_equipe(SESSION['CONNEXION'], nom_eq, couleur_eq, morpions_choisis)