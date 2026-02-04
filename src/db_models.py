#ExamenBloc2/src/db_models.py
'''
celui-ci est le script qui va définir les modèles de données pour interagir avec la base de données MySQL en utilisant SQLAlchemy ORM.
Il inclut la définition des tables, des colonnes, des types de données, et des relations entre les tables si nécessaire.
'''
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean # Importer les types de colonnes nécessaires
from sqlalchemy.orm import declarative_base # Importer la base déclarative pour les modèles
from sqlalchemy import create_engine # Importer la fonction pour créer une connexion à la base de données
from src.config import  SQLALCHEMY_DATABASE_URL # Importer l'URL de connexion MySQL depuis le fichier de configuration avec SQLALCHEMY_DATABASE_URL
# from src.config import MYSQL_TABLE_NAME # Importer le nom de la table depuis le fichier de configuration
Base = declarative_base() # Créer la base déclarative pour les modèles
"""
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

class Employee(Base):
    """
    Modèle SQLAlchemy aligné sur le DataFrame nettoyé des employés.
    """
    __tablename__ = "employees"

    employees_id = Column(String(36), primary_key=True)

    employees_personal_first_name = Column(String(50), nullable=False)
    employees_personal_last_name = Column(String(50), nullable=False)
    employees_personal_email = Column(String(120), nullable=True)
    employees_personal_country = Column(String(60), nullable=True)
    employees_personal_age = Column(Integer, nullable=True)
    employees_personal_gender = Column(String(10), nullable=True)
    employees_personal_marital_status = Column(String(20), nullable=True)

    employees_company_name = Column(String(100), nullable=True)
    employees_company_num_employees = Column(String(20), nullable=True)
    employees_company_benefits = Column(String(255), nullable=True)
    employees_company_main_area_of_expertise = Column(String(200), nullable=True)
    employees_company_headquarters = Column(String(120), nullable=True)

    employees_job_salary = Column(Float, nullable=True)
    employees_job_department = Column(String(40), nullable=True)
    employees_job_join_date = Column(DateTime, nullable=True)
    employees_job_position_level = Column(String(20), nullable=True)
    employees_job_performance_score = Column(Float, nullable=True)
    employees_job_last_promotion_date = Column(DateTime, nullable=True)
    
    employees_experience_experience_years = Column(Integer, nullable=True)
    employees_experience_has_certifications = Column(Boolean, nullable=True)
    employees_experience_education_level = Column(String(30), nullable=True)
    employees_experience_work_hours_per_week = Column(Integer, nullable=True)
    employees_experience_projects_completed = Column(Integer, nullable=True)
    

if __name__ == "__main__":
    engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)
    Base.metadata.create_all(engine)
    print("Tables ensured (created if missing).") 