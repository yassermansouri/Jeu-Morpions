from model.model import *

SESSION['morpions'] = get_instances(SESSION['CONNEXION'], 'morpion')
SESSION['message_config'] = ''