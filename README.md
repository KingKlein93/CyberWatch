# CyberWatch V5 — Mise en service

Pour mettre à jour un dépôt actif, remplacer index.html, push.py, .github/workflows/update.yml et README.md à leur emplacement actuel. Conserver les versions en ligne de news.json et push-state.json pour préserver l’historique. Ne pas importer le ZIP comme fichier unique.

1. Vérifier la variable Actions ONESIGNAL_APP_ID (identique à push-config.js) et le secret ONESIGNAL_API_KEY de la même application. Ne jamais publier la clé.
2. Lancer Actualiser CyberWatch dans Actions pour déployer. Une exécution peut notifier les abonnés si le créneau est inédit. Les créneaux déjà enregistrés restent ignorés.
3. Sur le téléphone, ouvrir le Centre de notifications, cocher Minuit et Midi puis enregistrer. Vérifier les deux mentions et la fin de l’identifiant. Dans OneSignal, contrôler que cet abonnement est actif et que les tags midnight et noon valent yes. Tester uniquement sur cet appareil depuis OneSignal.
4. À la prochaine édition, consulter Bulletins et alertes OneSignal dans Actions. Rechercher l’ID dans les rapports OneSignal et vérifier l’audience et la livraison. Un ID confirme la création du message uniquement. Les tags affichés sur le site proviennent du SDK local.

Déclenchements à 00 h et 12 h (Paris), puis à la minute 17 de chaque heure. La collecte et le déploiement précèdent les notifications. Retards possibles. Un bulletin sans ID reste à reprendre jusqu’à la fin de la demi-journée. Les alertes individuelles sans audience sont journalisées puis ignorées. Les badges du site résultent de règles sur le texte RSS et ne constituent pas une validation officielle.

# CyberWatch
1. Créer un dépôt GitHub public gratuit et importer tous les fichiers, y compris .github/workflows/update.yml (le dossier caché doit être conservé).
2. Dans Settings > Pages, choisir GitHub Actions comme source.
3. Dans Actions, lancer Actualiser CyberWatch > Run workflow. Autoriser les droits d’écriture du workflow si nécessaire.
4. L'adresse du site apparaît dans Settings > Pages. Les visiteurs n'ont pas besoin de compte.

Le workflow collecte les RSS toutes les heures et aux deux éditions. Les tâches GitHub peuvent être retardées ou désactivées en cas d'inactivité. Le workflow publie directement sur GitHub Pages. Les extraits sont dans la langue source et non des résumés IA. L'archive conserve jusqu'à 600 articles. Aucun service payant requis. Test local : python3 -m http.server 8000, puis http://localhost:8000. Pour collecter : python3 update.py.

## V2 : notifications push
La collecte passe à une fois par heure. Les bulletins sont envoyés au premier passage réussi de chaque demi-journée (heure de Paris), les alertes à la détection. Les horaires ne sont pas garantis. La première collecte initialise les alertes sans envoyer tout l'historique. Les alertes France et CVE sont des heuristiques sur les titres/extraits, pas des validations officielles.
1. Créer une application Web Push OneSignal, configurer l'origine HTTPS exacte du site GitHub Pages et le chemin du service worker (par exemple /CyberWatch/OneSignalSDKWorker.js, scope /CyberWatch/). Utiliser un seul projet par origine si nécessaire.
2. Mettre l'App ID public dans push-config.js et dans Settings > Secrets and variables > Actions > Variables (ONESIGNAL_APP_ID). Ajouter la clé REST API dans Secrets (ONESIGNAL_API_KEY), jamais dans le code public. Si l'environnement github-pages restreint les secrets, les configurer dans cet environnement.
3. Lancer le workflow et ouvrir le site HTTPS. Sur iPhone iOS 16.4+, ajouter à l'écran d'accueil puis ouvrir l'icône; sur Android utiliser un navigateur compatible. Activer les notifications via le bouton.
4. Tester avec une notification de test depuis OneSignal. L'offre gratuite et ses limites sont à vérifier lors de l'inscription. Aucun paiement n'est intégré au code. GitHub Actions peut retarder ou suspendre les tâches.

## V3
43 flux candidats (RSS directs et recherches Google Actualités par domaine). Les flux ne sont pas validés en ligne. Installer feedparser==6.0.11 avant la collecte locale. Les catégories Russie-Ukraine et Police Paris sont incluses dans les bulletins; les alertes push exceptionnelles restent cyber. Archive maximale 3000 articles, 500 par catégorie.
