"""Moteur de matching et recommandation"""

import pandas as pd
import json
from config import Config
from salary_service import SalaryNormalizer
from location_service import LocationService
from skill_service import SkillExtractor
from collections import Counter

class JobMatchingEngine:
    """Moteur principal de matching d'offres d'emploi"""
    
    def __init__(self, csv_path):
        print("🚀 Initialisation du système...")
        self.config = Config()
        
        # Charger données
        print("📂 Chargement des données...")
        self.df = pd.read_csv(csv_path)
        self._rename_columns()
        
        # Services
        self.salary_service = SalaryNormalizer()
        self.location_service = LocationService()
        self.skill_service = SkillExtractor()
        
        # Normaliser salaires
        print("💰 Normalisation des salaires...")
        issues = self.salary_service.detect_issues(self.df)
        print(f"   • Problèmes: {issues['too_low']} trop bas, {issues['suspicious']} suspects")
        
        self.df['salary_normalized'] = self.df.apply(
            lambda row: self.salary_service.normalize(row['max_salary'], row.get('title', '')),
            axis=1
        )
        valid = self.df['salary_normalized'].notna().sum()
        print(f"   • Normalisés: {valid}/{len(self.df)} ({valid/len(self.df)*100:.1f}%)")
        
        # Extraire compétences
        print("🔧 Extraction des compétences...")
        self.df['skills'] = self.df['description'].apply(self.skill_service.extract)
        
        # Parser localisations
        print("📍 Parsing des localisations...")
        self.df['location_parsed'] = self.df['location_clean'].apply(self.location_service.parse)
        self.location_service.build_knowledge_base(self.df)
        
        print(f"✅ {len(self.df)} offres chargées\n")
    
    def _rename_columns(self):
        """Renomme les colonnes pour standardisation"""
        mapping = {
            'clean_description': 'description',
            'job_title_standard': 'title',
            'salary_max': 'max_salary',
            'salary_min': 'min_salary'
        }
        self.df = self.df.rename(columns=mapping)
    
    def calculate_score(self, job, profile, debug=False):
        """
        Calcule le score de matching
        
        Args:
            job: Offre d'emploi (Series)
            profile: Profil utilisateur (dict)
            debug: Activer mode debug
            
        Returns:
            Score (float) ou dict si debug=True
        """
        score = 0
        details = {
            'exact_skills': [],
            'similar_skills': [],
            'skill_score': 0,
            'title_score': 0,
            'location_score': 0,
            'total': 0
        }
        
        # 1. Compétences (70 points)
        job_skills = set(job.get('skills', []))
        user_skills = set(s.lower().strip() for s in profile.get('skills', []))
        
        if user_skills and job_skills:
            # Exactes (5 pts, max 50)
            exact = job_skills & user_skills
            exact_score = min(len(exact) * self.config.EXACT_SKILL_POINTS, self.config.MAX_SKILL_SCORE)
            score += exact_score
            details['exact_skills'] = list(exact)
            details['skill_score'] += exact_score
            
            # Similaires (3 pts, max 20)
            similar_count = 0
            similar_list = []
            for user_skill in user_skills:
                if user_skill not in exact:
                    for job_skill in job_skills:
                        if self.skill_service.are_similar(user_skill, job_skill):
                            similar_count += 1
                            similar_list.append(f"{user_skill}≈{job_skill}")
                            break
            
            similar_score = min(similar_count * self.config.SIMILAR_SKILL_POINTS, self.config.MAX_SIMILAR_SCORE)
            score += similar_score
            details['similar_skills'] = similar_list
            details['skill_score'] += similar_score
        
        # 2. Titre (20 points)
        role = profile.get('desired_role', '')
        if role and not pd.isna(job.get('title')):
            title = str(job['title']).lower()
            role = role.lower()
            
            if role in title or title in role:
                title_score = 20
            elif set(role.split()).issubset(set(title.split())):
                title_score = 15
            elif len(set(role.split()) & set(title.split())) >= len(role.split()) * 0.5:
                title_score = 10
            else:
                title_score = 0
            
            score += title_score
            details['title_score'] = title_score
        
        # 3. Localisation (10 points)
        location = profile.get('location', '')
        if location:
            match, loc_score = self.location_service.match(job.get('location_clean', ''), location)
            if match:
                location_points = loc_score * self.config.MAX_LOCATION_SCORE
                score += location_points
                details['location_score'] = location_points
        
        details['total'] = min(score, 100)
        
        return details if debug else details['total']
    
    def get_recommendations(self, profile, top_n=None, min_score=None):
        """
        Génère les recommandations
        
        Args:
            profile: Profil utilisateur
            top_n: Nombre de recommandations
            min_score: Score minimum
            
        Returns:
            DataFrame avec recommandations
        """
        top_n = top_n or self.config.TOP_N
        min_score = min_score or self.config.MIN_MATCH_SCORE
        
        print("🔍 Recherche des meilleures offres...")
        filtered = self.df.copy()
        
        # Filtre salaire
        min_salary = profile.get('min_salary', 0)
        if min_salary > 0:
            filtered = filtered[
                filtered['salary_normalized'].notna() & 
                (filtered['salary_normalized'] >= min_salary)
            ]
            print(f"   • Salaire >= ${min_salary:,}: {len(filtered)} offres")
        
        # Filtre localisation
        location = profile.get('location', '')
        if location:
            filtered['_match'] = filtered['location_clean'].apply(
                lambda x: self.location_service.match(x, location)[0]
            )
            filtered = filtered[filtered['_match']].drop('_match', axis=1)
            print(f"   • Localisation ({location}): {len(filtered)} offres")
        
        if len(filtered) == 0:
            print("❌ Aucune offre trouvée")
            return pd.DataFrame()
        
        # Scoring
        filtered['match_score'] = filtered.apply(
            lambda job: self.calculate_score(job, profile), axis=1
        )
        
        # Distribution
        print(f"\n   📊 Distribution:")
        for range_name, (min_s, max_s) in [('80-100%', (80, 100)), ('60-79%', (60, 80)), 
                                             ('40-59%', (40, 60)), ('20-39%', (20, 40))]:
            count = len(filtered[(filtered['match_score'] >= min_s) & (filtered['match_score'] < max_s)])
            if count > 0:
                print(f"      • {range_name}: {count} offres")
        
        # Filtre score
        recommendations = filtered[filtered['match_score'] >= min_score].copy()
        recommendations = recommendations.sort_values('match_score', ascending=False)
        
        print(f"   ✅ {len(recommendations)} recommandations (score >= {min_score}%)\n")
        
        return recommendations.head(top_n)
    
    def get_analytics(self):
        """Génère les analytics du marché"""
        analytics = {}
        
        # Top compétences
        all_skills = []
        for skills in self.df['skills']:
            all_skills.extend(skills)
        
        skill_counts = Counter(all_skills)
        analytics['top_skills'] = [
            {'skill': skill, 'count': int(count), 
             'category': self.skill_service.get_category(skill)}
            for skill, count in skill_counts.most_common(10)
        ]
        
        # Salaires moyens
        salary_by_role = {}
        for _, job in self.df.iterrows():
            if pd.notna(job.get('salary_normalized')) and pd.notna(job.get('title')):
                role = str(job['title']).split()[0]
                if role not in salary_by_role:
                    salary_by_role[role] = []
                salary_by_role[role].append(float(job['salary_normalized']))
        
        analytics['top_salaries'] = [
            {'role': role, 'avg': int(sum(sals)/len(sals)), 'count': len(sals)}
            for role, sals in sorted(salary_by_role.items(), 
                                    key=lambda x: sum(x[1])/len(x[1]), 
                                    reverse=True)[:10]
        ]
        
        # Localisations
        analytics['top_locations'] = [
            {'location': str(loc), 'count': int(count)}
            for loc, count in self.df['location_clean'].value_counts().head(10).items()
        ]
        
        # Stats globales
        analytics['total'] = int(len(self.df))
        analytics['remote'] = int(len(self.df[self.df['location_parsed'].apply(lambda x: x.get('is_remote', False))]))
        analytics['valid_salaries'] = int(self.df['salary_normalized'].notna().sum())
        
        return analytics
    







    
    def print_job(self, job, show_score=False, show_debug=False, profile=None):
        """Affiche une offre formatée"""
        print("=" * 80)
        
        if show_score and 'match_score' in job.index:
            emoji = " " if job['match_score'] >= 80 else " " if job['match_score'] >= 65 else " " if job['match_score'] >= 50 else " "
            print(f"{emoji} SCORE: {job['match_score']:.1f}%")
            
            if show_debug and profile:
                details = self.calculate_score(job, profile, debug=True)
                print(f"\n Détail:")
                if details['exact_skills']:
                    print(f"   • Compétences exactes: {', '.join(details['exact_skills'])}")
                if details['similar_skills']:
                    print(f"   • Similaires: {', '.join(details['similar_skills'][:2])}")
                print(f"   • Titre: {details['title_score']:.0f} pts")
                print(f"   • Localisation: {details['location_score']:.1f} pts")
        
        print(f" {job['title']}")
        print(f" {job['company_name']}")
        if pd.notna(job.get('location_clean')):
            print(f" {job['location_clean']}")
        if pd.notna(job.get('salary_normalized')):
            print(f" ${job['salary_normalized']:,.0f}/an")
        if job.get('skills'):
            print(f" {', '.join(job['skills'][:6])}")
        print("=" * 80)
