# CyberWatch
1. Créer un dépôt GitHub public gratuit et importer tous les fichiers, y compris .github/workflows/update.yml (le dossier caché doit être conservé).
2. Dans Settings > Pages, choisir GitHub Actions comme source.
3. Dans Actions, lancer Actualiser CyberWatch > Run workflow. Autoriser les droits d’écriture du workflow si nécessaire.
4. L'adresse du site apparaît dans Settings > Pages. Les visiteurs n'ont pas besoin de compte.

Le workflow collecte les RSS deux fois par jour. Les tâches GitHub peuvent être retardées ou désactivées en cas d'inactivité. Le workflow publie directement sur GitHub Pages. Les extraits sont dans la langue source et non des résumés IA. L'archive conserve jusqu'à 600 articles. Aucun service payant requis. Test local : python3 -m http.server 8000, puis http://localhost:8000. Pour collecter : python3 update.py.

## V2 : notifications push
La collecte passe à une fois par heure. Les bulletins sont envoyés au premier passage réussi de chaque demi-journée (heure de Paris), les alertes à la détection. Les horaires ne sont pas garantis. La première collecte initialise les alertes sans envoyer tout l'historique. Les alertes France et CVE sont des heuristiques sur les titres/extraits, pas des validations officielles.
1. Créer une application Web Push OneSignal, configurer l'origine HTTPS exacte du site GitHub Pages et le chemin du service worker (par exemple /CyberWatch/OneSignalSDKWorker.js, scope /CyberWatch/). Utiliser un seul projet par origine si nécessaire.
2. Mettre l'App ID public dans push-config.js et dans Settings > Secrets and variables > Actions > Variables (ONESIGNAL_APP_ID). Ajouter la clé REST API dans Secrets (ONESIGNAL_API_KEY), jamais dans le code public. Si l'environnement github-pages restreint les secrets, les configurer dans cet environnement.
3. Lancer le workflow et ouvrir le site HTTPS. Sur iPhone iOS 16.4+, ajouter à l'écran d'accueil puis ouvrir l'icône; sur Android utiliser un navigateur compatible. Activer les notifications via le bouton.
4. Tester avec une notification de test depuis OneSignal. L'offre gratuite et ses limites sont à vérifier lors de l'inscription. Aucun paiement n'est intégré au code. GitHub Actions peut retarder ou suspendre les tâches.

## V3
43 flux candidats (RSS directs et recherches Google Actualités par domaine). Les flux ne sont pas validés en ligne. Installer feedparser==6.0.11 avant la collecte locale. Les catégories Russie-Ukraine et Police Paris sont incluses dans les bulletins; les alertes push exceptionnelles restent cyber. Archive maximale 3000 articles, 500 par catégorie.
