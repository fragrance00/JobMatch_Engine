"""Configuration globale du système"""

class Config:
    """Paramètres de configuration"""
    
    # Fichiers
    DEFAULT_CSV = "data_cleaned_final.csv"
    
    # Scoring
    EXACT_SKILL_POINTS = 5
    SIMILAR_SKILL_POINTS = 3
    MAX_SKILL_SCORE = 50
    MAX_SIMILAR_SCORE = 20
    MAX_TITLE_SCORE = 20
    MAX_LOCATION_SCORE = 10
    
    # Salaires
    MIN_VALID_SALARY = 23000
    MAX_VALID_SALARY = 1000000
    HOURLY_TO_ANNUAL = 2080
    MONTHLY_TO_ANNUAL = 12
    
    # Recommandations
    MIN_MATCH_SCORE = 30
    TOP_N = 10