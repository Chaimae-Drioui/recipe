# Santé & Territoires — TTA

**Datathon Data-Territoires 2026 — Prototype de diagnostic territorial**  
**Région : Tanger-Tétouan-Al Hoceïma (Maroc)**

Application interactive d'aide à la lecture des **disparités de ressources sanitaires**, de l'**accessibilité géographique aux soins en milieu rural**, et de la **population des douars relativement éloignés des services de santé**. Le prototype croise les indicateurs compilés à partir de données institutionnelles, le RGPH 2024 et des informations d'OpenStreetMap.

> **Important** : il s'agit d'une analyse exploratoire, et non d'un recensement exhaustif des infrastructures, d'une carte officielle des temps de trajet ou d'un modèle de besoins médicaux exacts.

## Les trois questions

1. **Disponibilité sanitaire :** où se situent les disparités de médecins, infirmiers, lits et établissements de soins primaires entre provinces ?
2. **Accessibilité :** quels territoires présentent les distances moyennes les plus élevées aux soins et comment l'environnement routier contribue-t-il à caractériser ces écarts ?
3. **Populations concernées :** combien de résidents, de personnes âgées de 60 ans ou plus et d'enfants de moins de 15 ans vivent dans des douars relativement éloignés, et quelles communes méritent une analyse approfondie ?

## Principaux résultats (2024)

- Région : 7,60 médecins publics et privés pour 10 000 habitants (ratio régional fourni dans le fichier institutionnel).
- Densités provinciales indicatives : 12,92 médecins/10 000 habitants à Tanger-Assilah, 2,37 à Chefchaouen, 1,17 à Fahs-Anjra.
- Distances aux soins renseignées pour **2 430 des 3 017 douars ruraux** ; **587 distances manquantes**.
- Avec un seuil descriptif de **10 km de distance moyenne par douar** : **921 douars**, représentant **461 016 habitants**, dont environ **51 639 personnes de 60 ans ou plus** et **138 344 enfants de moins de 15 ans**.
- Les **64 objets sanitaires d'OSM** sont une extraction *non exhaustive*, et ne doivent pas servir à établir le nombre total réel d'établissements.

Ces estimations ne sont pas des distances individuelles ; elles concernent les habitants des douars dont la *moyenne* des distances des logements atteint le seuil.

## Lancer l'application

Pré-requis : Python 3.10 ou plus récent.

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Le navigateur ouvrira le tableau de bord. Aucun compte, clé API, accès Internet à un serveur cartographique ou connexion à une base distante ne sont nécessaires pour lire les données prétraitées.

## Publier sur Streamlit Community Cloud

1. Créer un dépôt GitHub et y transférer le **contenu du dossier** de ce projet, en conservant l'arborescence.
2. Ouvrir https://share.streamlit.io/ et sélectionner **Create app**.
3. Choisir le dépôt GitHub, la branche `main` et le fichier principal `streamlit_app.py`.
4. Déployer ; une URL `*.streamlit.app` sera générée par le service.

Documentation officielle : https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

**Attention :** ce dépôt est préparé localement et n'est pas encore publié. Vérifier le lancement et les filtres sur Streamlit Community Cloud après déploiement.

## Arborescence

```text
sante-territoires-tta/
├── streamlit_app.py                 # Application, 3 axes + méthodologie
├── requirements.txt                 # Dépendances
├── README.md                        # Documentation du projet
├── .streamlit/config.toml           # Thème
├── .gitignore
├── data/
│   ├── provinces.csv                # Indicateurs régionaux harmonisés par province
│   ├── communes.csv                 # Résultats exploratoires par commune rurale
│   ├── douars.csv                   # RGPH 2024, douars et distances aux soins
│   ├── sensibilite.csv              # Analyse de sensibilité 5/10/15/20 km
│   ├── verification_10km.csv        # Vérification dérivée du fichier douars
│   ├── etablissements_osm.csv       # Points sanitaires OSM non exhaustifs
│   └── provinces.geojson            # Limites provinciales utilisées pour les cartes
├── assets/                          # Cartes et graphiques descriptifs des 3 axes
├── rapport/Rapport_Diagnostic_3_axes_TTA.docx  # Rapport de résultats
└── scripts/
    ├── validate_data.py            # Vérifications des fichiers
    └── rebuild_summary.py          # Recalcul des indicateurs au seuil 10 km
```

## Reproductibilité / provenance

Les données dans `data/` sont des **extractions et résultats préparés**, basés sur les fichiers partagés pour le Datathon :

- `healthcare_indicators_clean.xlsx` (indicateurs sanitaires provinciaux, années 2019, 2020, 2021, 2024, compilés à partir de la carte sanitaire) ;
- *Population et ménages par douar de la région TTA selon le RGPH 2024* (HCP) ;
- `healthcare_facilities_osm_clean.xlsx` et export OSM (objets sanitaires géolocalisés) ;
- `tta_roads_osm.gpkg` (tronçons routiers OSM ; les indicateurs agrégés du réseau sont stockés dans `provinces.csv`) ;
- `tta_admin_boundaries.geojson` (fonds administratifs).

Le fichier routier brut (environ 54 Mo) **n'est pas inclus** pour alléger le dépôt ; il est nécessaire pour recalculer entièrement les métriques du réseau routier. Les scripts fournis contrôlent la cohérence des bases préparées et recalculent des indicateurs du RGPH au seuil de 10 km, mais **ne reconstituent pas toute la chaîne d'extraction OSM initiale**. Pour une reproductibilité intégrale, publier séparément la version datée du GPKG source et documenter les requêtes OSM.

```bash
python scripts/validate_data.py
python scripts/rebuild_summary.py
```

## Méthodes, unités et limites

- **Densités sanitaires** : le nombre d'unités pour 10 000 habitants est dérivé des ratios « habitants par unité » des fichiers institutionnels ; valeur manquante = `ND`, et non zéro.
- **Distance aux soins** : le RGPH mesure, dans les douars ruraux, la distance moyenne des logements au centre de santé ou hôpital le plus proche. Une moyenne provinciale des distances de douar est pondérée par le nombre de ménages des douars renseignés.
- **Seuils** : 5, 10, 15 et 20 km sont des seuils **exploratoires**, non des normes de l'OMS.
- **Population concernée** : tous les résidents d'un douar dont la moyenne de distance atteint le seuil ; cela ne signifie pas que chaque individu parcourt lui-même cette distance.
- **Structure démographique** : les effectifs des classes d'âge sont estimés avec les pourcentages HCP par douar.
- **Couverture** : 587 des 3 017 douars ruraux n'ont pas de distance numérique ; les comparaisons de population utilisent uniquement les douars renseignés.
- **OSM** : les points sanitaires sont incomplets ; le réseau routier décrit les voies cartographiées, pas nécessairement l'état réel des routes. Aucun temps routier n'est calculé ici.
- **Échelles spatiales** : ressources sanitaires par province, distances et populations par douar rural ; prudence dans les rapprochements et les classements.
- **Interprétation** : associations descriptives uniquement. Les cartes ne déterminent ni les besoins médicaux réels ni des emplacements optimaux.

## Livrables Datathon suggérés

- Lien public vers le dépôt GitHub contenant ce code et ce README.
- Lien vers l'application Streamlit déployée.
- Rapport de 5–10 pages présentant données, méthodes, résultats et limites.
- Diapositives de démonstration, avec captures du dashboard et deux ou trois enseignements clés.

## Attribution

Projet pédagogique élaboré à partir des données communiquées par l'équipe du Datathon Data-Territoires 2026. Les noms des membres et de l'encadrement doivent être renseignés **par l'équipe** avant la publication. Les données OSM sont soumises à la licence ODbL et doivent être attribuées à © OpenStreetMap contributors. Vérifier les conditions de republication des jeux du HCP et des autres sources institutionnelles.
