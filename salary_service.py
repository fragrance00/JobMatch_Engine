"""Service de normalisation des salaires"""

import pandas as pd
import numpy as np
from config import Config

class SalaryNormalizer:
    """Normalise les salaires (hourly/mensuel → annuel)"""
    
    def __init__(self):
        self.config = Config()
    
    def normalize(self, salary, title=''):
        """
        Convertit un salaire en annuel
        
        Args:
            salary: Salaire brut
            title: Titre du poste
            
        Returns:
            Salaire annuel normalisé ou None
        """
        if pd.isna(salary) or salary <= 0:
            return None
        
        salary = float(salary)
        
        # Hourly → Annual (< 500)
        if salary < 500:
            annual = salary * self.config.HOURLY_TO_ANNUAL
            return annual if self.config.MIN_VALID_SALARY <= annual <= self.config.MAX_VALID_SALARY else None
        
        # Mensuel → Annual (500-25000)
        elif 500 <= salary < 25000:
            annual = salary * self.config.MONTHLY_TO_ANNUAL
            return annual if self.config.MIN_VALID_SALARY <= annual <= self.config.MAX_VALID_SALARY else None
        
        # Déjà annuel (25k-1M)
        elif self.config.MIN_VALID_SALARY <= salary <= self.config.MAX_VALID_SALARY:
            return salary
        
        return None
    
    def detect_issues(self, df, column='max_salary'):
        """
        Détecte les problèmes de salaires
        
        Args:
            df: DataFrame
            column: Nom de la colonne salaire
            
        Returns:
            Dict avec statistiques
        """
        return {
            'too_low': len(df[df[column] < 1000]),
            'suspicious': len(df[(df[column] >= 1000) & (df[column] < 25000)]),
            'too_high': len(df[df[column] > self.config.MAX_VALID_SALARY]),
            'missing': df[column].isna().sum(),
            'valid': len(df[(df[column] >= 25000) & (df[column] <= self.config.MAX_VALID_SALARY)])
        }
