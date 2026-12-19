# Analyse de la mobilité urbaine à Kinshasa

## 1. Présentation du projet

Ce projet porte sur l'analyse des données de transport public de Kinshasa à partir de données GTFS (*General Transit Feed Specification*).

Il vise à exploiter les données de transport afin de mieux comprendre l'organisation du réseau, les caractéristiques des lignes, les arrêts et les services de transport.

Une attention particulière est accordée à la comparaison de deux campagnes de données : **GTFS_WET** et **GTFS_DRY**.

Le projet met en œuvre un pipeline de traitement et d'analyse de données fondé sur une architecture Data Lake.

## 2. Objectifs

- Explorer et comprendre les données GTFS de Kinshasa.
- Comparer les données des campagnes WET et DRY.
- Mettre en place un pipeline de traitement distribué.
- Organiser les données selon les couches Bronze, Silver et Gold.
- Construire un modèle dimensionnel pour l'analyse.
- Exploiter les données préparées avec DuckDB.
- Présenter les résultats dans un tableau de bord interactif.

## 3. Architecture technique

Le projet repose sur les technologies suivantes :

| Technologie | Rôle |
|---|---|
| Docker Compose | Déploiement de l'environnement |
| PySpark | Traitement et préparation des données |
| SeaweedFS | Stockage distribué compatible S3 |
| Parquet | Stockage analytique |
| DuckDB | Interrogation et analyse des données |
| dbt | Transformation et modélisation analytique |
| Streamlit | Création du tableau de bord |
| Plotly | Visualisation interactive |

L'architecture développée est une implémentation locale destinée à démontrer les différentes étapes du pipeline de données.

## 4. Architecture du pipeline

Le traitement suit une organisation en trois couches :

### Bronze — Données brutes

Cette couche conserve les données GTFS issues des campagnes WET et DRY après leur ingestion.

### Silver — Données préparées

Cette couche contient les données nettoyées et préparées pour les traitements analytiques.

### Gold — Données analytiques

Cette couche contient les tables organisées pour faciliter les analyses, notamment les dimensions et les tables de faits.

## 5. Structure du dépôt

```text
mobilite_kinshasa/
├── dashboard/
│   └── app.py
├── notebooks/
│   ├── 01_exploration_donnees_mobilite.ipynb
│   ├── 02_bronze_ingestion.ipynb
│   ├── 03_silver_preparation.ipynb
│   └── 04_dbt_analytics.ipynb
├── data/
│   ├── gtfs_wet/
│   └── gtfs_dry/
├── data_lake/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── dbt/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   └── tests/
├── results/
├── docker-compose.yml
├── .gitignore
└── README.md
```

Les données sources, les résultats locaux et les fichiers internes de stockage ne sont pas nécessairement versionnés dans Git.

## 6. Installation et lancement

### Prérequis

- Docker
- Docker Compose
- Git

### Récupération du projet

```bash
git clone <URL_DU_DEPOT>
cd mobilite_kinshasa
```

### Démarrage des services

```bash
docker compose up -d
```

### Vérification des conteneurs

```bash
docker compose ps
```

### Accès aux interfaces

- JupyterLab : http://localhost:8888
- Dashboard : http://localhost:8501
- SeaweedFS S3 : http://localhost:8333

## 7. Notebooks

Les notebooks documentent les principales étapes du projet :

1. `01_exploration_donnees_mobilite.ipynb` : exploration et compréhension des données.
2. `02_bronze_ingestion.ipynb` : ingestion des données dans la couche Bronze.
3. `03_silver_preparation.ipynb` : nettoyage et préparation des données.
4. `04_dbt_analytics.ipynb` : travaux de modélisation et d'analyse analytique.

## 8. Tableau de bord

Le tableau de bord développé avec Streamlit et Plotly permet de présenter les résultats des analyses de mobilité.

Il constitue une interface de visualisation des indicateurs et des informations extraites des données préparées.

## 9. État du projet

L'architecture locale et les principaux composants du pipeline ont été mis en place.

Le projet constitue une démonstration pratique de l'exploitation de données de transport public à travers une architecture moderne de traitement et d'analyse de données.
