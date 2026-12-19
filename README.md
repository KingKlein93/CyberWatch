# CyberWatch V5

Tableau de veille cyber, Russie-Ukraine et sécurité publique à Paris.
Les badges de priorité sont calculés à partir des titres et extraits RSS.
Vérifier la source avant toute décision.

## Actualisation

GitHub Actions lance update.py à la minute 17 de chaque heure, ainsi
qu’à minuit et midi, heure de Paris. Les exécutions peuvent être décalées.
Le workflow publie le site sur GitHub Pages et sauvegarde news.json dans Git.
Conserver ce fichier pour préserver les archives (500 articles par catégorie).

Pour publier manuellement, ouvrir Actions → Actualiser CyberWatch → Run workflow
sur main. La source de GitHub Pages doit être GitHub Actions.

## Aperçu local

Depuis la racine du dépôt, lancer `python3 -m http.server 8000 --bind 127.0.0.1`
puis ouvrir http://127.0.0.1:8000/. Pour actualiser les données en local,
installer `feedparser==6.0.11` puis lancer `python3 update.py`.
