
# ExamenBloc2

Projet d’examen axé sur un pipeline de données (extraction → transformation → chargement), un modèle de régression, et l’analyse de l’impact écologique des phases du projet.

## Structure du projet (début)

```
ExamenBloc2/
	.env
	docker-compose.yml
	requirements.txt
	data/
		raw/
		processed/
		features/
	artifacts/
	notebooks/
		exploration.ipynb
	reports/
		emissions/
	src/
		config.py
		db_models.py
		extract_transform.py
		ingest.py
		train_regression.py
		eco_impact.py
		eco_report.py
```

## À propos du notebook

Le notebook [notebooks/exploration.ipynb](notebooks/exploration.ipynb) est **exploratoire**. Le travail d’extraction et de transformation **final** est fait par le script [src/extract_transform.py](src/extract_transform.py).

## Prérequis

- Python 3.10+
- Docker + Docker Compose (pour MySQL, phpMyAdmin, Kafka)

## Installation

1. Créer et activer un environnement virtuel.
2. Installer les dépendances :

```
pip install -r requirements.txt
```

## Configuration (.env)

Le fichier [.env](.env) contient la configuration de la base MySQL, Kafka et CodeCarbon.
Vérifie au minimum ces variables :

- `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`, `MYSQL_HOST`, `MYSQL_PORT`
- `KAFKA_BOOTSTRAP_SERVERS`
- `CC_OUTPUT_DIR` (par défaut `reports/emissions`)

## Démarrer les services (MySQL + Kafka)

```
docker compose up -d
```

## Pipeline pas à pas

### 1) Extraction & Transformation (ETL)

Script principal : [src/extract_transform.py](src/extract_transform.py)

- Télécharge le dataset brut.
- Nettoie et transforme les données.
- Génère les fichiers nettoyés dans :
	- data/processed/employees_cleaned.csv
	- data/processed/employees_cleaned.parquet
	- data/processed/employees_cleaned.json

Commande :

```
python -m src.extract_transform
```

### 2) Chargement en base (SQL)

Script : [src/ingest.py](src/ingest.py)

Le chargement suit le modèle défini dans [src/db_models.py](src/db_models.py) et utilise l’URL SQLAlchemy configurée dans [src/config.py](src/config.py).

Commande :

```
python -m src.ingest
```

### 3) Entraînement du modèle de régression

Script : [src/train_regression.py](src/train_regression.py)

- Prépare les features.
- Entraîne un modèle de régression.
- Sauvegarde les artefacts dans :
	- artifacts/regression_model.joblib
	- artifacts/regression_model_meta.json
	- data/features/regression_employees_features_train.csv
	- data/features/regression_employees_features_test.csv

Commande :

```
python -m src.train_regression
```

### 4) Impact écologique

Deux scripts dédiés :

- [src/eco_impact.py](src/eco_impact.py) : mesure l’empreinte carbone des phases (ETL, ingestion, training). Utilisé via `track_phase(...)` dans les scripts.
- [src/eco_report.py](src/eco_report.py) : agrège les mesures et génère un rapport.

Commande pour générer le rapport :

```
python -m src.eco_report
```

Le rapport est écrit dans :
- reports/eco_report.md
- reports/eco_report.csv

## Notes importantes

- Le pipeline complet est **scripté** dans le dossier [src/](src/).
- Le notebook sert à **explorer** les données, pas à exécuter le pipeline final.
- Les chemins de données sont centralisés dans [src/config.py](src/config.py).
- Pour le détail du fonctionnement, se référer directement aux scripts cités ci-dessus.
