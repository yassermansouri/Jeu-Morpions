# BDW-jeu de morpion avancé

#rani de config-bd.toml fi gitignore beh mykhrjch fi git sema min tclonih der config t3k 
---

# hay lik etape lwla beh tclonih fel pc taek

```bash
# Cloner le repo GitLab
git clone https://forge.univ-lyon1.fr/p2509822/bdw-jeu-de-morpion-avance.git

# Aller dans le dossier du projet
cd bdw-jeu-de-morpion-avance

# Vérifier que tu es sur main
git checkout main

```

---

## hdi kbel a chaque fois tbda tcodi

Chaque fois que tu veux commencer à travailler sur le projet :

```bash
# Se placer sur la branche principale
git checkout main

# Récupérer les dernières modifications du repo distant
git pull origin main

```

> ⚠️ Important : toujours commencer depuis main pour être à jour avant de créer une branche.
> 

---

## hna kifh dir branche jdida lel taches taek

Chaque modification doit se faire sur une **nouvelle branche**, pas directement sur `main` :

```bash
# Créer et se déplacer sur une nouvelle branche
git checkout -b ma-branche

# Exemple :
git checkout -b modification-morpion

```

> Nom de branche : choisis quelque chose de clair pour ta tâche (ex: feature-login, fix-bug-readme).
> 

---

## Travailler sur le code

- Modifier les fichiers, coder, tester…
- Vérifier les changements :

```bash
git status        # voir quels fichiers ont été modifiés
git diff          # voir exactement ce qui a été changé

```

- Ajouter les fichiers modifiés au commit :

```bash
git add fichier1 fichier2   # ajouter fichiers spécifiques
# ou
git add .                   # ajouter tous les fichiers modifiés

```

- Faire un commit avec un message clair :

```bash
git commit -m "Explication courte de la modification"

```

---

## Pousser ta branche sur GitLab

```bash
git push origin ma-branche

```

> GitLab te proposera alors de créer une Merge Request depuis cette branche vers main.
> 

---

## Mettre à jour ta branche si `main` a avancé

Si ton binôme a poussé des modifications pendant que tu travaillais :

```bash
# Se placer sur main et récupérer les dernières modifs
git checkout main
git pull origin main

# Revenir sur ta branche
git checkout ma-branche

# Fusionner main dans ta branche pour être à jour
git merge main

# Résoudre les conflits s’il y en a, puis commit et push
git add .
git commit -m "Résolution conflits"
git push origin ma-branche

```

---

##  Merge Request (MR)

1. Sur GitLab, clique sur **Create Merge Request** pour ta branche.
2. Si tout est prêt, marque la MR comme **Ready** (pas Draft).
3. Une fois approuvée et sans conflits, tu peux **Merge** ou laisser GitLab auto-merge si activé.

---

## Après merge

Après que ta branche a été mergée dans `main` :

```bash
# Aller sur main
git checkout main

# Récupérer les dernières modifications
git pull origin main

# Supprimer la branche locale si elle n’est plus utile
git branch -d ma-branche

# Supprimer la branche distante si nécessaire
git push origin --delete ma-branche

