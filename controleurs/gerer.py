from model.model import *
from logzero import logger

# Charger les équipes pour affichage
SESSION['equipe'] = get_instances(SESSION['CONNEXION'], 'equipe')

if POST:
	id_equipe = POST.get('equipe_cliquer', [None])
	if isinstance(id_equipe, list):
		id_equipe = id_equipe[0]
	if id_equipe:
		msg = supprimer_equipe(SESSION['CONNEXION'], id_equipe)
		SESSION['message'] = msg
		SESSION['equipe'] = get_instances(SESSION['CONNEXION'], 'equipe')
	else:
		logger.debug("Aucun id_equipe trouvé dans POST")

