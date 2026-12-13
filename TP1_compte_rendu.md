# TP1 – Maîtrise de Git

**Yasmine JAOU** · FIA5 · MLOps · Année universitaire 2026-2027

Dépôt : https://github.com/gityasmine/fraud-detection-mlops

Ce compte-rendu répond aux questions du TP. Chaque réponse est illustrée par des commandes réellement exécutées dans ce dépôt ; l'historique Git du dépôt en garde la trace.

---

## Partie 1 – Préparation de l'environnement Git

Une clé SSH est configurée sur le compte GitHub. Le test de connexion répond :

```text
$ ssh -T git@github.com
Hi gityasmine! You've successfully authenticated, but GitHub does not provide shell access.
```

### Q4. Comment vérifier la configuration actuelle de Git (nom d'utilisateur, e-mail) ?

```bash
git config user.name
git config user.email
git config --list --show-origin
```

Les deux premières commandes affichent le nom et l'e-mail utilisés pour les commits. La troisième liste toute la configuration et indique le fichier d'où vient chaque valeur (`~/.gitconfig` pour le niveau global, `.git/config` pour le dépôt).

### Q5. Comment modifier son adresse e-mail si elle a été mal configurée ?

```bash
git config --global user.email "nouvel.email@exemple.com"   # pour tous les dépôts
git config user.email "nouvel.email@exemple.com"            # pour ce dépôt seulement
```

Les commits déjà créés gardent l'ancienne adresse. Pour corriger le dernier commit, s'il n'a pas encore été partagé :

```bash
git commit --amend --reset-author --no-edit
```

---

## Partie 2 – Création d'un nouveau projet

Le dépôt `fraud-detection-mlops` a été créé sur GitHub **sans README**, puis cloné en SSH :

```bash
git clone git@github.com:gityasmine/fraud-detection-mlops.git
cd fraud-detection-mlops
```

### Q6. Comment ajouter un README.md oublié et committer ?

```bash
echo "# fraud-detection-mlops" > README.md
git add README.md
git commit -m "Ajout du README"
git push -u origin master
```

C'est le premier commit du dépôt (`Ajout du README`).

### Q7. Comment définir un dépôt distant s'il n'a pas été configuré à la création ?

```bash
git remote add origin git@github.com:gityasmine/fraud-detection-mlops.git
git remote -v
git push -u origin master
```

`remote add` associe le dépôt distant au nom `origin`. `remote -v` permet de vérifier :

```text
origin  git@github.com:gityasmine/fraud-detection-mlops.git (fetch)
origin  git@github.com:gityasmine/fraud-detection-mlops.git (push)
```

L'option `-u` lie la branche locale `master` à `origin/master`, si bien qu'un simple `git push` ou `git pull` suffit ensuite. Si un remote `origin` existe déjà avec une mauvaise URL, on le corrige avec `git remote set-url origin <url>`.

---

## Partie 3 – Concepts de base de Git

Le fichier `eda.py` a été créé puis committé (`Premier commit : ajout de eda.py`). La commande `git diff <commit1> <commit2>` affiche les différences entre deux commits, par exemple :

```text
$ git diff HEAD~1 HEAD --stat
 eda.py | 1 +
 1 file changed, 1 insertion(+)
```

### Q3. Comment annuler les modifications locales d'un fichier avant de l'ajouter à l'index ?

```bash
git restore eda.py
```

L'ancienne syntaxe équivalente est `git checkout -- eda.py`. Les modifications annulées sont définitivement perdues. Pour retirer un fichier de l'index sans perdre ses modifications, on utilise `git restore --staged eda.py`.

Exemple exécuté :

```text
$ echo "print('modif a annuler')" >> eda.py
$ git status -s
 M eda.py
$ git restore eda.py
$ git status -s
                        # plus aucune modification
```

### Q4. Comment visualiser les fichiers prêts à être committés (staging) ?

```bash
git status          # section « Changes to be committed »
git status -s       # format court : M en 1re colonne = indexé
git diff --staged   # détail des modifications indexées
```

Exemple exécuté :

```text
$ git status -s
M  eda.py
$ git diff --staged --stat
 eda.py | 1 +
 1 file changed, 1 insertion(+)
```

---

## Partie 4 – Collaborer sur Git

La branche `experiment-eda` a été créée, modifiée puis poussée :

```bash
git branch experiment-eda
git checkout experiment-eda
git add .
git commit -m "Modification de experiment-eda"
git push origin experiment-eda
```

### Gestion d'un conflit

La ligne 2 de `eda.py` (lecture du CSV) a été modifiée différemment dans les deux branches, puis fusionnée :

```text
$ git merge experiment-eda
CONFLIT (contenu) : Conflit de fusion dans eda.py
La fusion automatique a échoué ; réglez les conflits et validez le résultat.

$ cat eda.py
import pandas as pd
<<<<<<< HEAD
df = pd.read_csv('data/fraud.csv', sep=',')
=======
df = pd.read_csv('data/transactions.csv')
>>>>>>> experiment-eda
```

La résolution garde le chemin de `experiment-eda` et le séparateur explicite de `master`. Elle a été validée par :

```bash
git add .
git commit -m "Résolution du conflit"
```

### Q4. Comment suivre (track) un dépôt distant et récupérer toutes ses branches ?

```bash
git fetch --all                          # récupère toutes les branches distantes
git branch -r                            # les liste
git switch --track origin/experiment-eda # crée une branche locale qui suit la distante
git branch -vv                           # vérifie le suivi
```

Exemple exécuté :

```text
$ git branch -r
  origin/HEAD -> origin/master
  origin/experiment-eda
  origin/master
$ git switch --track origin/experiment-eda
la branche 'experiment-eda' est paramétrée pour suivre 'origin/experiment-eda'.
```

Pour suivre automatiquement toutes les branches distantes, on peut boucler : `for b in $(git branch -r | grep -v HEAD); do git branch --track "${b#origin/}" "$b"; done`.

### Q5. Comment supprimer une branche locale après l'avoir fusionnée dans master ?

```bash
git checkout master
git branch -d experiment-eda
```

L'option `-d` refuse de supprimer une branche non fusionnée ; `-D` force la suppression. Pour supprimer aussi la branche distante : `git push origin --delete experiment-eda`.

```text
$ git branch -d experiment-eda
Branche experiment-eda supprimée (précédemment 033c065).
```

---

## Partie 5 – Rebase d'une branche sur master

Un commit a été ajouté sur `experiment-eda` pendant que `master` avançait (mise à jour du README). Ensuite :

```bash
git checkout master
git pull origin master
git checkout experiment-eda
git rebase master
git checkout master
git merge experiment-eda      # fast-forward : pas de commit de fusion
git push origin master
```

```text
$ git rebase master
Rebasage et mise à jour de refs/heads/experiment-eda avec succès.
$ git merge experiment-eda
Mise à jour 4048906..033c065
Fast-forward
```

### Q8. Comment interrompre un rebase en cours en cas d'erreur ?

```bash
git rebase --abort
```

La branche revient exactement à son état d'avant le rebase. Démonstration sur une branche de test qui produisait un conflit :

```text
$ git rebase master
CONFLIT (contenu) : Conflit de fusion dans eda.py
$ git rebase --abort
$ git status
Sur la branche demo-abort      # état d'origine restauré
```

`git rebase --skip` ignore le commit en conflit ; `git rebase --continue` reprend après résolution.

### Q9. Comment lister les commits qui vont être rebasés avant de lancer un rebase ?

```bash
git log --oneline master..experiment-eda
```

Cette commande affiche les commits présents dans `experiment-eda` et absents de `master`, c'est-à-dire ceux qui seront rejoués :

```text
$ git log --oneline master..experiment-eda
7ee2d54 EDA : distribution de la variable cible
```

---

## Historique final

```text
$ git log --oneline --graph --all
* 033c065 EDA : distribution de la variable cible      <- rebasé puis fusionné en fast-forward
* 4048906 README : description du projet
*   c9e5f23 Résolution du conflit
|\
| * 3a09aaa Modification dans experiment-eda
| * 3328f00 Modification de experiment-eda
* | 3c5b7f9 Modification dans master
|/
* 86bcb5c EDA : statistiques descriptives
* cd83535 Premier commit : ajout de eda.py
* c54cf09 Ajout du README
```

On y voit le commit de fusion qui résout le conflit (Partie 4), puis l'historique linéaire obtenu grâce au rebase (Partie 5).
