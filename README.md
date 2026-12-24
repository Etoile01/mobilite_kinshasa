# Analyse de la mobilité urbaine à Kinshasa

## 1. Présentation du projet

Ce projet porte sur l'exploitation et l'analyse des données de transport public de Kinshasa à partir de données GTFS (General Transit Feed Specification).

Il vise à étudier l'organisation du réseau de transport public, les lignes, les arrêts, les trajets et les horaires de circulation.

L'étude prend notamment en compte deux campagnes de données : GTFS_WET et GTFS_DRY.

Le projet met en œuvre une architecture de traitement et d'analyse organisée autour des couches Bronze, Silver et Gold.

## 2. Objectifs

- Explorer les données de transport public de Kinshasa.
- Comparer les campagnes GTFS_WET et GTFS_DRY.
- Mettre en place un processus d'ingestion et de préparation des données.
- Organiser les données selon une architecture Data Lake.
- Construire un modèle analytique dimensionnel.
- Exploiter les données avec DuckDB et dbt.
- Orchestrer les traitements avec Kestra.
- Gérer une ressource d'infrastructure Docker avec Terraform.
- Présenter les résultats dans un tableau de bord interactif.

## 3. Architecture technique

| Technologie | Utilisation |
|---|---|
| Docker et Docker Compose | Conteneurisation et gestion des services |
| JupyterLab | Environnement de développement |
| PySpark | Traitement et préparation des données |
| SeaweedFS | Stockage compatible avec l'API S3 |
| Parquet | Format de stockage analytique |
| DuckDB | Base de données analytique |
| dbt | Transformation et modélisation |
| Kestra | Orchestration des traitements |
| Terraform | Gestion d'une ressource Docker |
| Streamlit | Tableau de bord |
| Plotly | Visualisations interactives |

## 4. Architecture du pipeline

Le pipeline repose sur trois couches :

### Bronze – Données brutes

Cette couche accueille les données GTFS après leur ingestion et conserve les données sources avant leur préparation.

### Silver – Données préparées

Cette couche contient les données nettoyées, structurées et préparées pour les traitements analytiques.

### Gold – Données analytiques

Cette couche regroupe les données organisées pour faciliter les analyses et la production d'indicateurs.

## 5. Modélisation analytique avec dbt

Le projet dbt est organisé en deux groupes de modèles.

### Staging

- stg_frequencies
- stg_routes
- stg_stop_times
- stg_stops
- stg_trips

### Marts

- dim_route
- dim_stop
- dim_trip
- fact_frequencies
- fact_stop_times

Les modèles staging sont configurés comme des vues et les modèles marts comme des tables.

Le fichier schema.yml permet de définir des tests de qualité sur les données.

## 6. Orchestration avec Kestra

Le workflow est défini dans `orchestration/kinshasa_mobility.yml`.

Identifiant : `kinshasa_mobility_analytics`

Il prévoit l'exécution des commandes :

- `dbt run` : exécution des transformations.
- `dbt test` : vérification des tests définis dans le projet.

Son exécution nécessite une instance Kestra opérationnelle, un accès à Docker et une configuration correcte des volumes et du profil dbt.

## 7. Infrastructure avec Terraform

Le dossier `terraform/` contient :

- `providers.tf` : configuration du fournisseur Docker.
- `variables.tf` : déclaration des variables.
- `main.tf` : définition du réseau Docker.
- `outputs.tf` : définition des sorties.

La configuration permet de créer un réseau Docker nommé `mobilite_kinshasa_network`.

## 8. Structure du dépôt

```text
mobilite_kinshasa/
├── dashboard/
│   └── app.py
├── dbt/
│   ├── dbt_project.yml
│   └── models/
│       ├── staging/
│       └── marts/
├── notebooks/
│   ├── 01_exploration_donnees_mobilite.ipynb
│   ├── 02_bronze_ingestion.ipynb
│   ├── 03_silver_preparation.ipynb
│   └── 04_dbt_analytics.ipynb
├── orchestration/
│   └── kinshasa_mobility.yml
├── terraform/
│   ├── main.tf
│   ├── outputs.tf
│   ├── providers.tf
│   └── variables.tf
├── docker-compose.yml
├── .gitignore
└── README.md
```

Les données sources, les résultats locaux et les fichiers internes de stockage ne sont pas versionnés.

## 9. Installation et lancement

### Prérequis

- Git
- Docker Desktop
- Docker Compose
- WSL 2 et Ubuntu sous Windows, le cas échéant

### Récupération du projet

```bash
git clone <URL_DU_DEPOT>
cd mobilite_kinshasa
```

### Démarrage des services

```bash
docker compose up -d
```

### Vérification

```bash
docker compose ps
```

### Accès aux services

- JupyterLab : http://localhost:8888
- Dashboard : http://localhost:8501
- Dashboard : https://mobilitekinshasa-wm7zdlhlcjqbyrx4bo8gwx.streamlit.app/
- API S3 SeaweedFS : http://localhost:8333

Le dashboard Streamlit est exécuté dans le conteneur Jupyter.

Pour le démarrer :

```bash
docker exec -d mobilite_jupyter bash -c "python -m streamlit run /home/jovyan/work/app/app.py --server.address 0.0.0.0 --server.port 8501"
```

## 10. Notebooks

Les notebooks documentent les principales étapes du projet :

1. `01_exploration_donnees_mobilite.ipynb` : exploration des données.
2. `02_bronze_ingestion.ipynb` : ingestion des données.
3. `03_silver_preparation.ipynb` : nettoyage et préparation.
4. `04_dbt_analytics.ipynb` : modélisation et analyse avec dbt.

## 11. Tableau de bord

Le tableau de bord est développé avec Streamlit et Plotly.

Il permet de présenter les informations et les indicateurs issus de l'analyse des données de mobilité urbaine.

Il constitue l'interface de visualisation des résultats du projet.

## 12. Sécurité et gestion des fichiers

Les fichiers de configuration locaux et les données sensibles ne doivent pas être publiés dans le dépôt Git.

Le fichier `.env`, l'état local de Terraform, les données sources, les résultats locaux et les fichiers internes de SeaweedFS sont exclus du versionnement.

Les utilisateurs doivent adapter les configurations nécessaires à leur environnement.

## 13. Conclusion

Ce projet met en œuvre une chaîne de traitement et d'analyse de données de transport public à Kinshasa.

L'association des outils de traitement, de stockage, de transformation, d'orchestration et de visualisation permet de construire une architecture analytique et de faciliter l'exploitation des données de mobilité urbaine.
