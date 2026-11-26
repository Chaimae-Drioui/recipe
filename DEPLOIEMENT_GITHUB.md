# Guide express — Publier l'application

1. Décompresser `sante-territoires-tta-github.zip` sur votre ordinateur.
2. Sur GitHub, créer un nouveau dépôt (p. ex. `sante-territoires-tta`).
3. Cliquer **Add file > Upload files** et déposer **tous les fichiers et sous-dossiers contenus dans `sante-territoires-tta/`**. Ne pas déposer uniquement le ZIP : GitHub ne l'extraira pas automatiquement.
4. Valider **Commit changes**. Vérifier que `streamlit_app.py`, `requirements.txt`, `README.md` et `data/` sont à la racine.
5. Ouvrir https://share.streamlit.io/ > **Create app** > choisir ce dépôt, branche `main`, fichier `streamlit_app.py`.
6. Lancer **Deploy**. Vérifier l'URL publiée, les quatre onglets, la carte provinciale, les filtres et les fichiers CSV téléchargeables.
7. Ajouter les membres de l'équipe au README, l'URL de l'application dans la description du dépôt et vérifier les autorisations de redistribution des données.

En cas d'erreur d'import de dépendances, consulter le journal de déploiement : toutes les bibliothèques utilisées sont déclarées dans `requirements.txt`.

**Note** : le ZIP contient une application fonctionnelle en code, mais le lancement dans Streamlit n'a pas pu être testé dans l'environnement de préparation faute d'installation de Streamlit. Les scripts de validation des CSV et la compilation Python ont été exécutés.
