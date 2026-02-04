# PreparationExamenBloc2/src/ingest.py
"""
Script d'ingestion (load) des données nettoyées dans une base SQL via SQLAlchemy ORM.

✅ IMPORTANT (pour Kafka) :
- Ce fichier expose une fonction réutilisable : ingest_clean_dataframe(df, engine=...)
- L'ingestion à partir d'un CSV est dans main() (donc pas exécutée à l'import)

employees_id                                string[python]
employees_personal.first_name               string[python]
employees_personal.last_name                string[python]
employees_personal.email                    string[python]
employees_personal.country                        category
employees_personal.age                               Int64
employees_personal.gender                         category
employees_personal.marital_status                 category
employees_company.name                            category
employees_company.num_employees             string[python]
employees_company.benefits                          object
employees_company.main_area_of_expertise            object
employees_company.headquarters                      object
employees_job.salary                               float64
employees_job.department                          category
employees_job.join_date                     datetime64[ns]
employees_job.position_level                      category
employees_job.performance_score                    float64
employees_job.last_promotion_date           datetime64[ns]
employees_experience.experience_years                Int64
employees_experience.has_certifications            boolean
employees_experience.education_level              category
employees_experience.work_hours_per_week             Int64
employees_experience.projects_completed              Int64
"""

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from src.config import SQLALCHEMY_DATABASE_URL, CLEAN_CSV_PATH
from src.db_models import Base, Employee

try:
    from src.eco_impact import track_phase  # NEW : mesure ingestion SQL (mode CLI)
except ModuleNotFoundError:  # fallback si module absent
    from contextlib import contextmanager

    @contextmanager
    def track_phase(_name):
        yield


def none_if_nan(value):
    """Convertit NaN/NaT en None (SQL)."""
    if pd.isna(value):
        return None
    return value


def ingest_clean_dataframe(df: pd.DataFrame, engine=None) -> dict:
    """
    Ingestion UPSERT (merge) depuis un DataFrame déjà "clean".

    Args:
        df: DataFrame avec les colonnes clean (voir projet)
        engine: engine SQLAlchemy optionnel (réutilisable côté Kafka)

    Returns:
        dict avec compteurs utiles (info/debug)
    """
    if engine is None:
        engine = create_engine(SQLALCHEMY_DATABASE_URL)

    # Tables
    Base.metadata.create_all(engine)

    # Harmoniser les noms de colonnes (point -> underscore)
    df = df.rename(columns=lambda c: c.replace(".", "_"))

    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    employees_count = 0

    try:
        with SessionLocal() as session:
            with session.begin():
                for row in df.itertuples(index=False):
                    # imprimer l'identifiant de l'employé en cours de traitement
                    print(f"Processing employee ID: {getattr(row, 'employees_id', None)}")
                    employee = Employee(
                        employees_id=none_if_nan(getattr(row, "employees_id")),
                        employees_personal_first_name=none_if_nan(getattr(row, "employees_personal_first_name")),
                        employees_personal_last_name=none_if_nan(getattr(row, "employees_personal_last_name")),
                        employees_personal_email=none_if_nan(getattr(row, "employees_personal_email")),
                        employees_personal_country=none_if_nan(getattr(row, "employees_personal_country")),
                        employees_personal_age=none_if_nan(getattr(row, "employees_personal_age")),
                        employees_personal_gender=none_if_nan(getattr(row, "employees_personal_gender")),
                        employees_personal_marital_status=none_if_nan(getattr(row, "employees_personal_marital_status")),
                        employees_company_name=none_if_nan(getattr(row, "employees_company_name")),
                        employees_company_num_employees=none_if_nan(getattr(row, "employees_company_num_employees")),
                        employees_company_benefits=none_if_nan(getattr(row, "employees_company_benefits")),
                        employees_company_main_area_of_expertise=none_if_nan(getattr(row, "employees_company_main_area_of_expertise")),
                        employees_company_headquarters=none_if_nan(getattr(row, "employees_company_headquarters")),
                        employees_job_salary=none_if_nan(getattr(row, "employees_job_salary")),
                        employees_job_department=none_if_nan(getattr(row, "employees_job_department")),
                        employees_job_join_date=none_if_nan(getattr(row, "employees_job_join_date")),
                        employees_job_position_level=none_if_nan(getattr(row, "employees_job_position_level")),
                        employees_job_performance_score=none_if_nan(getattr(row, "employees_job_performance_score")),
                        employees_job_last_promotion_date=none_if_nan(getattr(row, "employees_job_last_promotion_date")),
                        employees_experience_experience_years=none_if_nan(getattr(row, "employees_experience_experience_years")),
                        employees_experience_has_certifications=none_if_nan(getattr(row, "employees_experience_has_certifications")),
                        employees_experience_education_level=none_if_nan(getattr(row, "employees_experience_education_level")),
                        employees_experience_work_hours_per_week=none_if_nan(getattr(row, "employees_experience_work_hours_per_week")),
                        employees_experience_projects_completed=none_if_nan(getattr(row, "employees_experience_projects_completed")),
                    )
                    session.merge(employee)
                    employees_count += 1

        return {
            "employees_upserted": employees_count,
        }

    except SQLAlchemyError as e:
        raise RuntimeError(f"SQLAlchemyError ingestion clean dataframe: {e}") from e


def main():
    """Mode CLI : ingestion depuis le CSV clean."""
    # NEW : mesure l'ingestion batch CSV -> MySQL
    with track_phase("sql_ingestion_batch"):
        """Mode CLI : ingestion depuis le CSV clean."""
        engine = create_engine(SQLALCHEMY_DATABASE_URL)
        Base.metadata.create_all(engine)

        df = pd.read_csv(CLEAN_CSV_PATH)
        print(f"✅ CSV clean chargé : {df.shape[0]} lignes, {df.shape[1]} colonnes.")

        stats = ingest_clean_dataframe(df, engine=engine)
        print("✅ Ingestion terminée :", stats)


if __name__ == "__main__":
    main()