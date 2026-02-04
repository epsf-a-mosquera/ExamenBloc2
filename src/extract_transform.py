#ExamenBloc2/src/extract_transform.py
'''
Celui-ci est le script d'extraction et de transformation des données JSON.
Il lit les fichiers JSON, extrait les informations pertinentes, les transforme en un format structuré (DataFrame pandas), après nous rélisons des opérations de nettoyage et de transformation des données (les operation du notebook d'exploration).
Il sauvegarde ensuite les données transformées dans un fichier json, csv et parquet pour une utilisation ultérieure dans l'analyse ou la modélisation.
'''
import os # Pour les opérations liées au système de fichiers
import pathlib # Pour la manipulation des chemins de fichiers 
import json # Pour lire les fichiers JSON
import math # Pour les opérations mathématiques si nécessaire
import pandas as pd # Pour la manipulation des données
import numpy as np # Pour les opérations numériques
from src.config import RAW_JSONL_PATH, CLEAN_CSV_PATH, CLEAN_PARQUET_PATH, CLEAN_JSONL_PATH # Importer les configurations depuis le fichier config.py

try:
    from src.eco_impact import track_phase  # mesure carbone ETL
except ModuleNotFoundError:  # fallback si module absent
    from contextlib import contextmanager

    @contextmanager
    def track_phase(_name):
        yield
from src.eco_impact import track_phase  # mesure carbone ETL



# Fonction generique pour aplatir les colonnes imbriquées dans un DataFrame pandas
def flatten_json_columns(df):
    """
    Aplatit automatiquement toutes les colonnes contenant des dictionnaires.
    Args:
        df (pd.DataFrame): DataFrame avec éventuellement des colonnes de type dict
    Returns:
        pd.DataFrame: DataFrame aplati
    """
    import pandas as pd 
    df_flat = df.copy()
    for col in df_flat.columns:
        # Vérifie si la colonne contient des dictionnaires (au moins une ligne)
        if df_flat[col].apply(lambda x: isinstance(x, dict)).any():
            # Aplatit la colonne
            normalized = pd.json_normalize(df_flat[col])
            # Renomme les colonnes avec un préfixe pour éviter les collisions
            normalized.columns = [f"{col}_{subcol}" for subcol in normalized.columns]
            # Supprime la colonne originale et joint les nouvelles colonnes aplaties
            df_flat = df_flat.drop(columns=[col]).join(normalized)
    return df_flat

def telecharger_fichier(url, chemin_destination):
    import requests
    response = requests.get(url)
    with open(chemin_destination, 'wb') as f:
        f.write(response.content)
    print(f"Fichier téléchargé et enregistré sous {chemin_destination}")

# Fonction principale d'extraction et de transformation
def extract_transform():
    # NEW : mesure la phase ETL (lecture JSON -> nettoyage -> sauvegardes)
    with track_phase("etl_extract_transform"):
        # Télécharger le fichier JSON brut depuis l'URL
        url_data_raw = "https://dst-de.s3.eu-west-3.amazonaws.com/extract_async.json"
        
        # Sécurité : vérifier que le fichier source existe
        if not os.path.exists(RAW_JSONL_PATH):
            raise FileNotFoundError(f"Le fichier source {RAW_JSONL_PATH} n'existe pas.")
        # download the raw data file
        telecharger_fichier(url_data_raw, RAW_JSONL_PATH)
        
        # Étape d'extraction et de transformation
        # convertir le fichier JSON RAW_JSONL_PATH dans un DataFrame pandas
        try:
            df = pd.read_json(RAW_JSONL_PATH, lines=True)
        except ValueError:
            with open(RAW_JSONL_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "employees" in data:
                df = pd.json_normalize(data["employees"]).add_prefix("employees_")
            else:
                df = pd.json_normalize(data)

        # aplatissement des colonnes imbriquées (si nécessaire)
        df = flatten_json_columns(df)
        
         # Conversion des types de données du DataFrame aplati

        # convertir dates d'abord
        for col in ["employees_job.join_date", "employees_job.last_promotion_date"]:
            df[col] = pd.to_datetime(df[col], errors="coerce")

        dtype_map = {
            "employees_id": "string",
            "employees_personal.first_name": "string",
            "employees_personal.last_name": "string",
            "employees_personal.email": "string",
            "employees_personal.country": "category",
            "employees_personal.age": "Int64",
            "employees_personal.gender": "category",
            "employees_personal.marital_status": "category",
            "employees_company.name": "category",
            "employees_company.num_employees": "string",
            "employees_company.benefits": "object",
            "employees_company.main_area_of_expertise": "object",
            "employees_company.headquarters": "object",
            "employees_job.salary": "float64",
            "employees_job.department": "category",
            "employees_job.position_level": "category",
            "employees_job.performance_score": "float64",
            "employees_job.last_promotion_date": "datetime64[ns]",
            "employees_experience.experience_years": "Int64",
            "employees_experience.has_certifications": "boolean",
            "employees_experience.education_level": "category",
            "employees_experience.work_hours_per_week": "Int64",
            "employees_experience.projects_completed": "Int64",
        }
        
        df = df.astype(dtype_map)
        print(df.dtypes)
    
        # supprimer les lignes sans information sur le salaire
        df = df.dropna(subset=['employees_job.salary'])

        cat_cols = ["employees_personal.gender", "employees_personal.marital_status", "employees_company.name", "employees_job.department", "employees_job.position_level", "employees_experience.education_level"]
        

        # corriger les valeurs incohérentes dans la colonne 'employees_personal.gender'
        def corriger_genre(genre):
            if isinstance(genre, str):
                genre = genre.strip().lower()
                if genre in ['m', 'male']:
                    return 'M'
                elif genre in ['f', 'female']:
                    return 'F'
            return genre
        df['employees_personal.gender'] = df['employees_personal.gender'].apply(corriger_genre)
        # vérifier les valeurs corrigées
        print(df['employees_personal.gender'].value_counts())
        
        # nettoyage de categories
        def nettoyer_categories(df, colonnes):
            """
            Nettoie les colonnes catégorielles en supprimant les espaces et
            en convertissant les chaînes vides en valeurs manquantes (NA).
            """
            for col in colonnes:
                if col in df.columns:
                    if (
                        pd.api.types.is_object_dtype(df[col])
                        or pd.api.types.is_string_dtype(df[col])
                        or pd.api.types.is_categorical_dtype(df[col])
                    ):
                        df[col] = df[col].astype("string").str.strip()
                        df[col] = df[col].replace({"": pd.NA})
            return df

        # Nettoyer les colonnes catégorielles avant l'analyse
        df = nettoyer_categories(df, cat_cols)



        for col in cat_cols:
            if col in df.columns:
                mode_value = df[col].mode()[0]  # mode() renvoie une Series, on prend la première valeur
                df[col] = df[col].fillna(mode_value)  # fillna remplace NA par la mode


        numeric_cols = [
            "employees_personal.age",
            "employees_job.salary",
            "employees_job.performance_score",
            "employees_experience.experience_years",
            "employees_experience.work_hours_per_week",
            "employees_experience.projects_completed"]
        # On remplace par la médiane (plus robuste que la moyenne si outliers)
        if "employees_personal.age" in df.columns:
            median_a = df["employees_personal.age"].median()     # calcule la médiane
            df["employees_personal.age"] = (
                df["employees_personal.age"]
                .mask(df["employees_personal.age"] < 0, pd.NA)
                .fillna(median_a)
            )  # remplace NA et valeurs négatives par médiane
            df["employees_personal.age"] = df["employees_personal.age"].round().astype(int)   # arrondi puis cast en int
        if "employees_experience.experience_years" in df.columns:
            median_a = df["employees_experience.experience_years"].median()     # calcule la médiane
            df["employees_experience.experience_years"] = (
                df["employees_experience.experience_years"]
                .mask(df["employees_experience.experience_years"] < 0, pd.NA)
                .fillna(median_a)
            )  # remplace NA et valeurs négatives par médiane
            df["employees_experience.experience_years"] = df["employees_experience.experience_years"].round().astype(int)   # arrondi puis cast en int
        if "employees_experience.work_hours_per_week" in df.columns:
            median_a = df["employees_experience.work_hours_per_week"].median()     # calcule la médiane
            df["employees_experience.work_hours_per_week"] = (
                df["employees_experience.work_hours_per_week"]
                .mask(df["employees_experience.work_hours_per_week"] < 0, pd.NA)
                .fillna(median_a)
            )  # remplace NA et valeurs négatives par médiane
            df["employees_experience.work_hours_per_week"] = df["employees_experience.work_hours_per_week"].round().astype(int)   # arrondi puis cast en int
        if "employees_experience.projects_completed" in df.columns:
            median_a = df["employees_experience.projects_completed"].median()     # calcule la médiane
            df["employees_experience.projects_completed"] = df["employees_experience.projects_completed"].fillna(median_a)  # remplace NA par médiane
            df["employees_experience.projects_completed"] = df["employees_experience.projects_completed"].round().astype(int)   # arrondi puis cast en int
            
        # Si absent ou égal à 0, on remplace par la médiane (stratégie baseline)
        if "employees_job.performance_score" in df.columns:
            median_b = df["employees_job.performance_score"].median()  # calcule médiane
            df["employees_job.performance_score"] = (
                df["employees_job.performance_score"]
                .replace(0, pd.NA)
                .fillna(median_b)
            )

        if "employees_job.salary" in df.columns:
            median_b = df["employees_job.salary"].median()  # calcule médiane
            df["employees_job.salary"] = (
                df["employees_job.salary"]
                .replace(0, pd.NA)
                .fillna(median_b)
            )


        # Préparer les dossiers de sortie
        CLEAN_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

        # CSV : facile à relire, mais types parfois moins fiables
        df.to_csv(CLEAN_CSV_PATH, index=False)

        # Parquet : mieux pour les types/perf
        df.to_parquet(CLEAN_PARQUET_PATH, index=False)

        # JSONL : mieux pour les types/perf
        df.to_json(CLEAN_JSONL_PATH, orient="records", lines=True)  # lines=True json lines format
        
        # Génération de statistiques descriptives pour vérification
        print("Aperçu du DataFrame nettoyé :")
        print(df.info())
        print("Types de données finaux :")
        print(df.dtypes)
        print(f"aperçu des données :")
        print(df[cat_cols].head(10))
        with open("describe.txt", "w", encoding="utf-8") as f:
            f.write(df.describe(include="all").to_string())


if __name__ == "__main__":
    extract_transform()