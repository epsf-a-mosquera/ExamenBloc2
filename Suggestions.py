from pathlib import Path  # Pour manipuler les chemins de fichiers de façon indépendante du système d'exploitation
import json                # Pour lire/écrire des fichiers JSON
import math                # Fournit des fonctions mathématiques (ex: arrondis, contrôle de valeurs)
import pandas as pd        # Librairie pour l'analyse et la manipulation de données tabulaires
import numpy as np         # Gestion avancée des tableaux et des valeurs manquantes (np.nan)
import matplotlib.pyplot as plt  # Visualisation de données

# PROJECT_DIR : dossier racine du projet (notebook considéré comme dans un sous-dossier)
PROJECT_DIR = Path.cwd().parent  # chemin du notebook en cours d'exécution
# DATA_DIR : dossier principal pour toutes les données
DATA_DIR = PROJECT_DIR / "data"
# RAW_DIR : dossier pour les données brutes
RAW_DIR = DATA_DIR / "raw"
RAW_JSONL_PATH = RAW_DIR / "utilisateurs_travaillant_raw.jsonl"
url_data_raw = "https://dst-de.s3.eu-west-3.amazonaws.com/extract_async.json"

# Q.1. Écrire une fonction Python permettant de télécharger un fichier à partir d'un lien internet puis utiliser cette fonction avec le lien fourni précédemment pour pouvoir automatiquement télécharger les données déjà disponibles.
def telecharger_fichier(url, chemin_destination):
    import requests
    response = requests.get(url)
    with open(chemin_destination, 'wb') as f:
        f.write(response.content)
    print(f"Fichier téléchargé et enregistré sous {chemin_destination}")

# Q.2. Nous ne connaissons pas à l'avance le format des données. Lire le fichier téléchargé dans un dictionnaire Python et identifier toutes les keys présentes et uniques dans l'élément employees.

def extraire_keys_employees(chemin_fichier):
    with open(chemin_fichier, 'r', encoding='utf-8') as f:
        data = json.load(f)
    employees = data.get('employees', [])
    keys = set()
    for employee in employees:
        keys.update(employee.keys())
    return keys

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
    while True:
        dict_cols = [
            col for col in df_flat.columns
            if df_flat[col].apply(lambda x: isinstance(x, dict)).any()
        ]
        if not dict_cols:
            break
        for col in dict_cols:
            normalized = pd.json_normalize(df_flat[col]).add_prefix(f"{col}_")
            df_flat = df_flat.drop(columns=[col]).join(normalized)
    return df_flat

"""
{
    "employees": [
        {
            "id": 0,
            "personal": {
                "first_name": "\u041b\u0438\u043d",
                "last_name": "\u0412\u0430\u0441\u0438\u043b\u044c\u043a\u043e\u0432\u0430",
                "email": "\u043b\u0438\u043d\u0432\u0430\u0441\u0438\u043b\u044c\u043a\u043e\u0432\u0430@apple.ru",
                "country": "Russia",
                "age": 27,
                "gender": "F",
                "marital_status": "Married"
            },
            "company": {
                "name": "Apple",
                "num_employees": 154000,
                "benefits": "Health insurance, stock options, employee discounts, paid time off, on-site fitness centers",
                "main_area_of_expertise": "Consumer Electronics, Software",
                "headquarters": "Cupertino, California, USA"
            },
            "job": {
                "salary": 68000,
                "department": "Marketing",
                "join_date": "2023-07-12",
                "position_level": "Junior",
                "performance_score": 3,
                "last_promotion_date": "2023-07-23"
            },
            "experience": {
                "experience_years": 1,
                "has_certifications": false,
                "education_level": "PhD",
                "work_hours_per_week": 28,
                "projects_completed": 17
            }
        },
        {
            "id": 1,
            "personal": {
                "first_name": "Gina",
                "last_name": "Schober",
                "email": "gina.schober@facebook.de",
                "country": "Germany",
                "age": 59,
                "gender": "F",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Facebook",
                "num_employees": 86482,
                "benefits": "Health insurance, free meals, transportation reimbursement, wellness programs, stock options",
                "main_area_of_expertise": "Social Media, Technology",
                "headquarters": "Menlo Park, California, USA"
            },
            "job": {
                "salary": 68000,
                "department": "Sales",
                "join_date": "2014-03-01",
                "position_level": "Mid",
                "performance_score": 2
            },
            "experience": {
                "experience_years": 24,
                "has_certifications": true,
                "education_level": "Bachelor's",
                "work_hours_per_week": 42,
                "projects_completed": 23
            }
        },
        {
            "id": 2,
            "personal": {
                "first_name": "Christ\u00e8le",
                "last_name": "Lcq",
                "email": "christ\u00e8lelcq@amazon.fr",
                "country": "France",
                "age": 54,
                "gender": "F",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Amazon",
                "num_employees": 1298000,
                "benefits": "Health insurance, 401(k) plan, stock options, employee discounts, paid time off",
                "main_area_of_expertise": "E-commerce, Cloud Computing",
                "headquarters": "Seattle, Washington, USA"
            },
            "job": {
                "salary": 91000,
                "department": "HR",
                "join_date": "1992-02-29",
                "position_level": "Mid",
                "performance_score": 5,
                "last_promotion_date": "1992-03-25"
            },
            "experience": {
                "experience_years": 33,
                "has_certifications": true,
                "education_level": "High School",
                "work_hours_per_week": 48,
                "projects_completed": 19
            }
        },
        {
            "id": 3,
            "personal": {
                "first_name": "Angeliika",
                "last_name": "Piela",
                "email": "angeliika.piela@apple.pl",
                "country": "Poland",
                "age": 28,
                "gender": "F",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Apple",
                "num_employees": 154000,
                "benefits": "Health insurance, stock options, employee discounts, paid time off, on-site fitness centers",
                "main_area_of_expertise": "Consumer Electronics, Software",
                "headquarters": "Cupertino, California, USA"
            },
            "job": {
                "salary": 82000,
                "department": "Support",
                "join_date": "2022-09-02",
                "position_level": "Senior",
                "performance_score": 5,
                "last_promotion_date": "2022-09-16"
            },
            "experience": {
                "experience_years": 1,
                "has_certifications": true,
                "education_level": "High School",
                "work_hours_per_week": 60,
                "projects_completed": 50
            }
        },
        {
            "id": 4,
            "personal": {
                "first_name": "Melikee",
                "last_name": "Karak\u0131l\u0131\u00e7",
                "email": "",
                "country": "Turkey",
                "age": 39,
                "gender": "F",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Microsoft",
                "num_employees": 181000,
                "benefits": "Health insurance, 401(k) plan, stock options, paid time off, wellness programs",
                "main_area_of_expertise": "Software, Cloud Computing",
                "headquarters": "Redmond, Washington, USA"
            },
            "job": {
                "salary": 76000,
                "department": "HR",
                "join_date": "2013-11-13",
                "position_level": "Senior",
                "performance_score": 3,
                "last_promotion_date": "2013-11-14"
            },
            "experience": {
                "experience_years": 13,
                "has_certifications": false,
                "education_level": "High School",
                "work_hours_per_week": 31,
                "projects_completed": 27
            }
        },
        {
            "id": 5,
            "personal": {
                "first_name": "\u0141uczak",
                "last_name": "Wiatr",
                "email": "\u0142wiatr@google.pl",
                "country": "Poland",
                "age": 23,
                "gender": "F",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Google",
                "num_employees": 156500,
                "benefits": "Comprehensive health insurance, free meals, on-site gym, transportation reimbursement, generous parental leave",
                "main_area_of_expertise": "Technology, Internet Services",
                "headquarters": "Mountain View, California, USA"
            },
            "job": {
                "salary": 83000,
                "department": "Sales",
                "join_date": "2024-02-13",
                "position_level": "Mid",
                "performance_score": 8,
                "last_promotion_date": "2024-03-04"
            },
            "experience": {
                "experience_years": 0,
                "has_certifications": true,
                "education_level": "High School",
                "work_hours_per_week": 36,
                "projects_completed": 29
            }
        },
        {
            "id": 6,
            "personal": {
                "first_name": "Wonder",
                "last_name": "Bonin",
                "email": "wonder.b@google.fr",
                "country": "France",
                "age": 36,
                "gender": "M",
                "marital_status": "Single"
            },
            "company": {
                "name": "Google",
                "num_employees": 156500,
                "benefits": "Comprehensive health insurance, free meals, on-site gym, transportation reimbursement, generous parental leave",
                "main_area_of_expertise": "Technology, Internet Services",
                "headquarters": "Mountain View, California, USA"
            },
            "job": {
                "salary": 89000,
                "department": "Engineering",
                "join_date": "2018-04-22",
                "position_level": "Senior",
                "performance_score": 7,
                "last_promotion_date": "2018-05-07"
            },
            "experience": {
                "experience_years": 12,
                "has_certifications": false,
                "education_level": "Bachelor's",
                "work_hours_per_week": 36,
                "projects_completed": 33
            }
        },
        {
            "id": 7,
            "personal": {
                "first_name": "\u0421\u0443\u043a\u0430",
                "last_name": "\u0421\u0430\u043b\u0438\u043c\u043e\u0432",
                "email": "\u0441\u0443\u043a\u0430.\u0441\u0430\u043b\u0438\u043c\u043e\u0432@apple.ru",
                "country": "Russia",
                "age": 43,
                "gender": "M",
                "marital_status": "Single"
            },
            "company": {
                "name": "Apple",
                "num_employees": 154000,
                "benefits": "Health insurance, stock options, employee discounts, paid time off, on-site fitness centers",
                "main_area_of_expertise": "Consumer Electronics, Software",
                "headquarters": "Cupertino, California, USA"
            },
            "job": {
                "salary": 69000,
                "department": "Finance",
                "join_date": "2008-10-16",
                "position_level": "Junior",
                "performance_score": 3
            },
            "experience": {
                "experience_years": 19,
                "has_certifications": true,
                "education_level": "Master's",
                "work_hours_per_week": 27,
                "projects_completed": 42
            }
        },
        {
            "id": 8,
            "personal": {
                "first_name": "\u0414\u0430\u0443\u0440",
                "last_name": "\u0410\u043d\u0430\u0442\u043e\u043b\u0438\u0439",
                "email": "\u0434\u0430\u0443\u0440.\u0430\u043d\u0430\u0442\u043e\u043b\u0438\u0439@google.ru",
                "country": "Russia",
                "age": 20,
                "gender": "M",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Google",
                "num_employees": 156500,
                "benefits": "Comprehensive health insurance, free meals, on-site gym, transportation reimbursement, generous parental leave",
                "main_area_of_expertise": "Technology, Internet Services",
                "headquarters": "Mountain View, California, USA"
            },
            "job": {
                "salary": 69000,
                "department": "Finance",
                "join_date": "2023-09-07",
                "position_level": "Senior",
                "performance_score": 1,
                "last_promotion_date": "2023-09-30"
            },
            "experience": {
                "experience_years": 0,
                "has_certifications": true,
                "education_level": "Bachelor's",
                "work_hours_per_week": 45,
                "projects_completed": 38
            }
        },
        {
            "id": 9,
            "personal": {
                "first_name": "Goryana",
                "last_name": "\u0413\u044a\u0440\u043a\u043e\u0432",
                "email": "goryana\u0433\u044a\u0440\u043a\u043e\u0432@amazon.bg",
                "country": "Bulgaria",
                "age": 22,
                "gender": "F",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Amazon",
                "num_employees": 1298000,
                "benefits": "Health insurance, 401(k) plan, stock options, employee discounts, paid time off",
                "main_area_of_expertise": "E-commerce, Cloud Computing",
                "headquarters": "Seattle, Washington, USA"
            },
            "job": {
                "salary": 75000,
                "department": "Sales",
                "join_date": "2022-04-13",
                "position_level": "Junior",
                "performance_score": 9,
                "last_promotion_date": "2022-04-14"
            },
            "experience": {
                "experience_years": 2,
                "has_certifications": false,
                "education_level": "Bachelor's",
                "work_hours_per_week": 54,
                "projects_completed": 5
            }
        },
        {
            "id": 10,
            "personal": {
                "first_name": "Nazanin",
                "last_name": "Milli",
                "email": "",
                "country": "Turkey",
                "age": 48,
                "gender": "F",
                "marital_status": "Single"
            },
            "company": {
                "name": "Microsoft",
                "num_employees": 181000,
                "benefits": "Health insurance, 401(k) plan, stock options, paid time off, wellness programs",
                "main_area_of_expertise": "Software, Cloud Computing",
                "headquarters": "Redmond, Washington, USA"
            },
            "job": {
                "salary": 78000,
                "department": "Finance",
                "join_date": "2019-10-22",
                "position_level": "Senior",
                "performance_score": 6,
                "last_promotion_date": "2019-10-25"
            },
            "experience": {
                "experience_years": 4,
                "has_certifications": true,
                "education_level": "Bachelor's",
                "work_hours_per_week": 29,
                "projects_completed": 11
            }
        },
        {
            "id": 11,
            "personal": {
                "first_name": "Harper",
                "last_name": "Lang",
                "email": "harper.lang@apple.gb",
                "country": "United Kingdom",
                "age": 20,
                "gender": "F",
                "marital_status": ""
            },
            "company": {
                "name": "Apple",
                "num_employees": 154000,
                "benefits": "Health insurance, stock options, employee discounts, paid time off, on-site fitness centers",
                "main_area_of_expertise": "Consumer Electronics, Software",
                "headquarters": "Cupertino, California, USA"
            },
            "job": {
                "salary": 86000,
                "department": "Sales",
                "join_date": "2023-08-23",
                "position_level": "Mid",
                "performance_score": 10,
                "last_promotion_date": "2023-09-02"
            },
            "experience": {
                "experience_years": 0,
                "has_certifications": false,
                "education_level": "Master's",
                "work_hours_per_week": 24,
                "projects_completed": 16
            }
        },
        {
            "id": 12,
            "personal": {
                "first_name": "Solli",
                "last_name": "Tran",
                "email": "",
                "country": "Germany",
                "age": 31,
                "gender": "female",
                "marital_status": "Divorced"
            },
            "company": {
                "name": "Google",
                "num_employees": 156500,
                "benefits": "Comprehensive health insurance, free meals, on-site gym, transportation reimbursement, generous parental leave",
                "main_area_of_expertise": "Technology, Internet Services",
                "headquarters": "Mountain View, California, USA"
            },
            "job": {
                "salary": 74000,
                "department": "Engineering",
                "join_date": "2015-09-11",
                "position_level": "Junior",
                "performance_score": 5,
                "last_promotion_date": "2015-10-06"
            },
            "experience": {
                "experience_years": 9,
                "has_certifications": false,
                "education_level": "PhD",
                "work_hours_per_week": 31,
                "projects_completed": 46
            }
        },
        {
            "id": 13,
            "personal": {
                "first_name": "\u041d\u0443\u043d\u0443",
                "last_name": "\u0411\u0430\u0442\u044b\u0440\u043e\u0432",
                "email": "\u043d\u0443\u043d\u0443\u0431\u0430\u0442\u044b\u0440\u043e\u0432@apple.ru",
                "country": "Russia",
                "age": 19,
                "gender": "F",
                "marital_status": "Married"
            },
            "company": {
                "name": "Apple",
                "num_employees": 154000,
                "benefits": "Health insurance, stock options, employee discounts, paid time off, on-site fitness centers",
                "main_area_of_expertise": "Consumer Electronics, Software",
                "headquarters": "Cupertino, California, USA"
            },
            "job": {
                "salary": 80000,
                "department": "Support",
                "join_date": "2024-02-16",
                "position_level": "Mid",
                "performance_score": 9,
                "last_promotion_date": "2024-02-27"
            },
            "experience": {
                "experience_years": 0,
                "has_certifications": true,
                "education_level": "PhD",
                "work_hours_per_week": 44,
                "projects_completed": 2
            }
        },
        {
            "id": 14,
            "personal": {
                "first_name": "Tahirou",
                "last_name": "Chaib",
                "email": "tahirouchaib@facebook.fr",
                "country": "France",
                "age": 45,
                "gender": "M",
                "marital_status": "Married"
            },
            "company": {
                "name": "Facebook",
                "num_employees": 86482,
                "benefits": "Health insurance, free meals, transportation reimbursement, wellness programs, stock options",
                "main_area_of_expertise": "Social Media, Technology",
                "headquarters": "Menlo Park, California, USA"
            },
            "job": {
                "salary": 0,
                "department": "HR",
                "join_date": "2021-11-09",
                "position_level": "Mid",
                "performance_score": 2,
                "last_promotion_date": "2021-12-02"
            },
            "experience": {
                "experience_years": 2,
                "has_certifications": true,
                "education_level": "Bachelor's",
                "work_hours_per_week": 31,
                "projects_completed": 5
            }
        },
        {
            "id": 15,
            "personal": {
                "first_name": "Silva",
                "last_name": "Cal\u00ec",
                "email": "",
                "country": "Italy",
                "age": 42,
                "gender": "F",
                "marital_status": "Single"
            },
            "company": {
                "name": "Microsoft",
                "num_employees": 181000,
                "benefits": "Health insurance, 401(k) plan, stock options, paid time off, wellness programs",
                "main_area_of_expertise": "Software, Cloud Computing",
                "headquarters": "Redmond, Washington, USA"
            },
            "job": {
                "salary": 82000,
                "department": "Marketing",
                "join_date": "2018-10-03",
                "position_level": "Junior",
                "performance_score": 9,
                "last_promotion_date": "2018-10-23"
            },
            "experience": {
                "experience_years": 10,
                "has_certifications": true,
                "education_level": "PhD",
                "work_hours_per_week": 25,
                "projects_completed": 27
            }
        },
"""
# tranformer le fichier json téléchargé en un DataFrame pandas
df=pd.read_json(RAW_JSONL_PATH)

# Q.3. Les keys obtenues sont imbriquées. Aplatir la liste employees à l'aide d'une fonction Python en concaténant le nom des keys imbriquées et en mettant des valeurs nulles pour les lignes ne possédant pas certaines clés. Par exemple si la liste initiale ressemble à :
df = pd.json_normalize(json.load(open(RAW_JSONL_PATH))['employees'])
# alors la table aplatie doit ressembler à :


# définir le type de données approprié pour chaque colonne
employees_id                                 # int64
employees_personal.first_name                # str
employees_personal.last_name                 # str
employees_personal.email                     # str
employees_personal.country                   # category
employees_personal.age                       # int64
employees_personal.gender                    # category
employees_personal.marital_status            # category
employees_company.name                       # Category
employees_company.num_employees              # int64
employees_company.benefits                   # dictionary
employees_company.main_area_of_expertise     # dictionary
employees_company.headquarters               # dictionary
employees_job.salary                         # float64
employees_job.department                     # category
employees_job.join_date                      # datetime64[ns]
employees_job.position_level                 # category
employees_job.performance_score              # float64
employees_job.last_promotion_date            # datetime64[ns]
employees_experience.experience_years        # int64
employees_experience.has_certifications      # boolean
employees_experience.education_level         # category
employees_experience.work_hours_per_week    # int64
employees_experience.projects_completed     # int64


# convertir dates d'abord
for col in ["employees_job.join_date", "employees_job.last_promotion_date"]:
    df_flat[col] = pd.to_datetime(df_flat[col], errors="coerce")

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

df_flat = df_flat.astype(dtype_map)
print(df_flat.dtypes)


# Q.5.2 Identifier les valeurs manquantes du jeu de données. Existe t'il quelque chose qui pourrait justifier les valeurs manquantes en question ? Si oui, régler facilement le problème

"""
les colonnes avec des valeurs manquantes sont : 
                                        missing_count  missing_percentage
employees_job.join_date                       4434    8.87
employees_job.last_promotion_date             4393    8.79
employees_personal.marital_status             2063    4.13
employees_job.salary                          2063    4.13
employees_company.name                        2063    4.13
employees_company.benefits                    2063    4.13
employees_company.headquarters                2063    4.13
employees_company.main_area_of_expertise      2063    4.13
employees_job.department                      2063    4.13
employees_job.position_level                  2063    4.13
employees_job.performance_score               2063    4.13
employees_experience.experience_years         2063    4.13
employees_experience.has_certifications       2063    4.13
employees_experience.work_hours_per_week      2063    4.13
employees_experience.projects_completed       2063    4.13
employees_company.num_employees               2063    4.13

la raison probable est que certains employés n'ont pas de poste attribué (peut-être des stagiaires ou des employés en attente d'affectation), ce qui expliquerait l'absence de données liées à leur emploi et à leur expérience professionnelle.
Pour régler ce problème, on peut décider de remplir les valeurs manquantes avec des valeurs par défaut ou de les supprimer si elles sont trop nombreuses.

comment nottre intere est de entrener un model de machine learning sur les salaires, on peut supprimer les lignes avec des valeurs manquantes dans la colonne employees_job.salary.
# Supprimer les lignes avec des valeurs manquantes dans la colonne 'employees_job.salary'
df_cleaned = df_flat.dropna(subset=['employees_job.salary'])
"""

"""
--- Colonne: employees_personal.gender ---
Nombre de valeurs uniques : 6
employees_personal.gender
M         24225
F         23400
Female      652
Male        594
male        573
female      556
Name: count, dtype: int64

--- Colonne: employees_personal.marital_status ---
Nombre de valeurs uniques : 5
employees_personal.marital_status
Single      15270
Divorced    15266
Married     15015
             2386
NaN          2063
Name: count, dtype: int64

--- Colonne: employees_company.name ---
Nombre de valeurs uniques : 6
employees_company.name
Facebook     9716
Microsoft    9617
Google       9557
Apple        9539
Amazon       9508
NaN          2063
Name: count, dtype: int64

--- Colonne: employees_job.department ---
Nombre de valeurs uniques : 7
employees_job.department
HR             8099
Finance        8080
Engineering    8018
Sales          7965
Marketing      7937
Support        7838
NaN            2063
Name: count, dtype: int64

--- Colonne: employees_job.position_level ---
Nombre de valeurs uniques : 4
employees_job.position_level
Junior    16172
Senior    16004
Mid       15761
NaN        2063
Name: count, dtype: int64

--- Colonne: employees_experience.education_level ---
Nombre de valeurs uniques : 5
employees_experience.education_level
High School    13343
Bachelor's     11468
PhD            11359
Master's       11301
                2529
Name: count, dtype: int64

"""
# corriger les valeurs incohérentes dans la colonne 'employees_personal.gender'
def corriger_genre(genre):
    if isinstance(genre, str):
        genre = genre.strip().lower()
        if genre in ['m', 'male']:
            return 'M'
        elif genre in ['f', 'female']:
            return 'F'
    return genre
df_flat['employees_personal.gender'] = df_flat['employees_personal.gender'].apply(corriger_genre)
# vérifier les valeurs corrigées
print(df_flat['employees_personal.gender'].value_counts())
# Q.5.3 Analyser les colonnes catégorielles pour identifier les valeurs incohér

def nettoyer_categories(df, colonnes):
    """
    Nettoie les colonnes catégorielles en supprimant les espaces et
    en convertissant les chaînes vides en valeurs manquantes (NA).
    """
    df_clean = df.copy()
    for col in colonnes:
        if col in df_clean.columns:
            if (
                pd.api.types.is_object_dtype(df_clean[col])
                or pd.api.types.is_string_dtype(df_clean[col])
                or pd.api.types.is_categorical_dtype(df_clean[col])
            ):
                df_clean[col] = df_clean[col].astype("string").str.strip()
                df_clean[col] = df_clean[col].replace({"": pd.NA})
    return df_clean

# Nettoyer les colonnes catégorielles avant l'analyse
df_final = nettoyer_categories(df_final, cat_cols)

# Pour chaque colonne catégorielle existante, on affiche :
# - le nombre de valeurs uniques
# - les 20 modalités les plus fréquentes
for col in cat_cols:
    if col in df_final.columns:                          # on vérifie que la colonne existe
        print(f"\n--- Colonne: {col} ---")
        print("Nombre de valeurs uniques :", df_final[col].nunique(dropna=False))
        display(df_final[col].value_counts(dropna=False).head(20))
        
        

numeric_cols = [
    "employees_personal.age",
    "employees_job.salary",
    "employees_job.performance_score",
    "employees_experience.experience_years",
    "employees_experience.work_hours_per_week",
    "employees_experience.projects_completed"]
# On remplace par la médiane (plus robuste que la moyenne si outliers)
if "employees_personal.age" in df_final.columns:
    median_a = df_final["employees_personal.age"].median()     # calcule la médiane
    df_final["employees_personal.age"] = (
        df_final["employees_personal.age"]
        .mask(df_final["employees_personal.age"] < 0, pd.NA)
        .fillna(median_a)
    )  # remplace NA et valeurs négatives par médiane
    df_final["employees_personal.age"] = df_final["employees_personal.age"].round().astype(int)   # arrondi puis cast en int
if "employees_experience.experience_years" in df_final.columns:
    median_a = df_final["employees_experience.experience_years"].median()     # calcule la médiane
    df_final["employees_experience.experience_years"] = (
        df_final["employees_experience.experience_years"]
        .mask(df_final["employees_experience.experience_years"] < 0, pd.NA)
        .fillna(median_a)
    )  # remplace NA et valeurs négatives par médiane
    df_final["employees_experience.experience_years"] = df_final["employees_experience.experience_years"].round().astype(int)   # arrondi puis cast en int
if "employees_experience.work_hours_per_week" in df_final.columns:
    median_a = df_final["employees_experience.work_hours_per_week"].median()     # calcule la médiane
    df_final["employees_experience.work_hours_per_week"] = (
        df_final["employees_experience.work_hours_per_week"]
        .mask(df_final["employees_experience.work_hours_per_week"] < 0, pd.NA)
        .fillna(median_a)
    )  # remplace NA et valeurs négatives par médiane
    df_final["employees_experience.work_hours_per_week"] = df_final["employees_experience.work_hours_per_week"].round().astype(int)   # arrondi puis cast en int
if "employees_experience.projects_completed" in df_final.columns:
    median_a = df_final["employees_experience.projects_completed"].median()     # calcule la médiane
    df_final["employees_experience.projects_completed"] = df_final["employees_experience.projects_completed"].fillna(median_a)  # remplace NA par médiane
    df_final["employees_experience.projects_completed"] = df_final["employees_experience.projects_completed"].round().astype(int)   # arrondi puis cast en int
    
# Si absent ou égal à 0, on remplace par la médiane (stratégie baseline)
if "employees_job.performance_score" in df_final.columns:
    median_b = df_final["employees_job.performance_score"].median()  # calcule médiane
    df_final["employees_job.performance_score"] = (
        df_final["employees_job.performance_score"]
        .replace(0, pd.NA)
        .fillna(median_b)
    )

if "employees_job.salary" in df_final.columns:
    median_b = df_final["employees_job.salary"].median()  # calcule médiane
    df_final["employees_job.salary"] = (
        df_final["employees_job.salary"]
        .replace(0, pd.NA)
        .fillna(median_b)
    )