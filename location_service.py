"""Service de géolocalisation"""

import pandas as pd
from functools import lru_cache
from difflib import SequenceMatcher

class LocationService:
    """Gère le parsing et matching de localisations"""
    
    def __init__(self):
        self.knowledge_base = None
        self.us_states = {
            'ca', 'california', 'ny', 'new york', 'tx', 'texas', 'fl', 'florida',
            'il', 'illinois', 'pa', 'pennsylvania', 'oh', 'ohio', 'ga', 'georgia',
            'nc', 'north carolina', 'mi', 'michigan', 'nj', 'new jersey',
            'va', 'virginia', 'wa', 'washington', 'az', 'arizona', 'ma', 'massachusetts',
            'tn', 'tennessee', 'in', 'indiana', 'mo', 'missouri', 'md', 'maryland',
            'wi', 'wisconsin', 'co', 'colorado', 'mn', 'minnesota', 'sc', 'south carolina',
            'al', 'alabama', 'la', 'louisiana', 'ky', 'kentucky', 'or', 'oregon',
            'ok', 'oklahoma', 'ct', 'connecticut', 'ut', 'utah', 'ia', 'iowa',
            'nv', 'nevada', 'ar', 'arkansas', 'ms', 'mississippi', 'ks', 'kansas',
            'nm', 'new mexico', 'ne', 'nebraska', 'wv', 'west virginia', 'id', 'idaho',
            'hi', 'hawaii', 'nh', 'new hampshire', 'me', 'maine', 'ri', 'rhode island',
            'mt', 'montana', 'de', 'delaware', 'sd', 'south dakota', 'nd', 'north dakota',
            'ak', 'alaska', 'vt', 'vermont', 'wy', 'wyoming'
        }
    
    @lru_cache(maxsize=1000)
    def parse(self, location):
        """
        Parse une localisation
        
        Args:
            location: String de localisation
            
        Returns:
            Dict avec city, state, country, is_remote
        """
        if pd.isna(location) or not location:
            return {'city': None, 'state': None, 'country': None, 'is_remote': False}
        
        loc = str(location).strip().lower()
        
        if 'remote' in loc:
            return {'city': None, 'state': None, 'country': None, 'is_remote': True}
        
        parts = [p.strip() for p in loc.split(',')]
        result = {'city': None, 'state': None, 'country': None, 'is_remote': False}
        
        if len(parts) >= 2:
            result['city'] = parts[0]
            if parts[1] in self.us_states:
                result['state'] = parts[1]
                result['country'] = 'united states'
        elif len(parts) == 1:
            if parts[0] in self.us_states:
                result['state'] = parts[0]
                result['country'] = 'united states'
            elif parts[0] in ['united states', 'usa', 'us']:
                result['country'] = 'united states'
            else:
                result['city'] = parts[0]
        
        return result
    
    def match(self, loc1, loc2):
        """
        Compare deux localisations
        
        Args:
            loc1: Localisation 1
            loc2: Localisation 2
            
        Returns:
            Tuple (match: bool, score: float)
        """
        if not loc1 or not loc2:
            return False, 0.0
        
        parsed1 = self.parse(loc1)
        parsed2 = self.parse(loc2)
        
        # Remote
        if parsed1['is_remote'] and parsed2['is_remote']:
            return True, 1.0
        
        # Similarité textuelle
        similarity = SequenceMatcher(None, str(loc1).lower(), str(loc2).lower()).ratio()
        if similarity > 0.85:
            return True, similarity
        
        # Ville exacte
        if parsed1['city'] and parsed2['city'] and parsed1['city'] == parsed2['city']:
            return True, 1.0
        
        # État strict (si recherche par état, uniquement cet état)
        if parsed2['state'] and not parsed2['city']:
            return (parsed1['state'] == parsed2['state']), 0.9
        
        # Pays
        if parsed2['country'] and not parsed2['state'] and not parsed2['city']:
            if parsed1['country'] == parsed2['country']:
                return True, 0.75
            if parsed1['state'] in self.us_states and parsed2['country'] == 'united states':
                return True, 0.75
        
        # Même état
        if parsed1['state'] and parsed2['state'] and parsed1['state'] == parsed2['state']:
            return True, 0.8
        
        return False, 0.0
    
    def build_knowledge_base(self, df, location_column='location_clean'):
        """
        Construit la base de connaissance géographique
        
        Args:
            df: DataFrame avec localisations
            location_column: Nom de la colonne
        """
        knowledge = {
            'countries': set(),
            'states': set(),
            'cities': set()
        }
        
        for loc in df[location_column].dropna().unique():
            parsed = self.parse(loc)
            if parsed['city']:
                knowledge['cities'].add(parsed['city'])
            if parsed['state']:
                knowledge['states'].add(parsed['state'])
            if parsed['country']:
                knowledge['countries'].add(parsed['country'])
        
        self.knowledge_base = knowledge
        return knowledge
