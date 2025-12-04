from model.model import *




nb_m = count_instances (SESSION['CONNEXION'], 'morpion')
nb_eq = count_instances (SESSION['CONNEXION'], 'equipe')
nb_par = count_instances (SESSION['CONNEXION'], 'partie')
SESSION['nbr_inst_morpions'] = nb_m[0][0]
SESSION['nbr_inst_equipes'] = nb_eq[0][0]
SESSION['nbr_inst_parties'] = nb_par[0][0]



eq = victoire (SESSION['CONNEXION'], 'equipe')

if eq and len(eq)<0 :
    SESSION['eq1'] = 'eq'
    SESSION['eq2'] = 'eq'
    SESSION['eq3'] = 'eq'
    SESSION['vect1'] = 'vect'
    SESSION['vect2'] ='vect'
    SESSION['vect3'] ='vect'
elif  eq and len (eq)>=3 :
    SESSION['eq1'] = eq[0][0]
    SESSION['eq2'] = eq[1][0]
    SESSION['eq3'] = eq[2][0]
    SESSION['vect1'] = eq[0][1]
    SESSION['vect2'] =eq[1][1]
    SESSION['vect3'] =eq[2][1]
elif    eq and len (eq)==2 :
    SESSION['eq1'] = 'eq'
    SESSION['eq2'] = 'eq'
    SESSION['vect1'] = 'vect'
    SESSION['vect2'] ='vect'
    
elif    eq and len (eq)==1 :
    SESSION['eq1'] = eq[0][0]
    SESSION['vect1'] = eq[0][1]



min, max = min_max_temps(SESSION['CONNEXION'], 'partie')
SESSION['min']=min
SESSION['max']=max


REQUEST_VARS['moy_journal']= moyenne_journal (SESSION['CONNEXION'], 'journal')