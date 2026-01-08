"""Service d'extraction de compétences"""

import re
import pandas as pd
from collections import Counter

class SkillExtractor:
    """Extrait et compare les compétences"""
    
    def __init__(self):
        self.skills_db = {
            'languages': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 
                         'ruby', 'php', 'go', 'rust', 'scala', 'kotlin', 'swift', 'r'],
            'frontend': ['react', 'angular', 'vue', 'html', 'css', 'sass', 'less'],
            'backend': ['node', 'nodejs', 'django', 'flask', 'spring', 'express'],
            'databases': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle'],
            'cloud': ['aws', 'azure', 'gcp', 'cloud', 'ec2', 's3'],
            'devops': ['docker', 'kubernetes', 'jenkins', 'gitlab', 'ci/cd', 'terraform'],
            'data': ['machine learning', 'ml', 'deep learning', 'data science', 'ai',
                    'pandas', 'numpy', 'tensorflow', 'pytorch'],
            'soft_skills': ['leadership', 'management', 'communication', 'teamwork',
                           'problem solving', 'analytical', 'critical thinking']
        }
        
        self.all_skills = []
        for skills in self.skills_db.values():
            self.all_skills.extend(skills)
        
        self.similar_skills = {
            'python': ['java', 'javascript', 'ruby', 'go'],
            'react': ['angular', 'vue'],
            'aws': ['azure', 'gcp', 'cloud'],
            'docker': ['kubernetes'],
            'mysql': ['postgresql', 'sql', 'oracle'],
            'mongodb': ['cassandra', 'redis']
        }
    
    def extract(self, text):
        """
        Extrait les compétences d'un texte
        
        Args:
            text: Texte à analyser
            
        Returns:
            Liste de compétences trouvées
        """
        if pd.isna(text) or not text:
            return []
        
        text_lower = text.lower()
        found = set()
        
        for skill in self.all_skills:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.add(skill)
        
        return list(found)
    
    def get_category(self, skill):
        """Retourne la catégorie d'une compétence"""
        for category, skills in self.skills_db.items():
            if skill.lower() in skills:
                return category
        return None
    
    def are_similar(self, skill1, skill2):
        """
        Vérifie si deux compétences sont similaires
        
        Args:
            skill1: Compétence 1
            skill2: Compétence 2
            
        Returns:
            bool
        """
        s1, s2 = skill1.lower(), skill2.lower()
        
        if s1 == s2:
            return True
        
        # Compétences explicitement similaires
        if s1 in self.similar_skills and s2 in self.similar_skills[s1]:
            return True
        if s2 in self.similar_skills and s1 in self.similar_skills[s2]:
            return True
        
        # Même catégorie
        cat1 = self.get_category(s1)
        cat2 = self.get_category(s2)
        if cat1 and cat2 and cat1 == cat2:
            return True
        
        return False
