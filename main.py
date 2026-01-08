
from matching_engine import JobMatchingEngine
import json

def main():
    """Fonction principale"""
    
    # Initialiser
    engine = JobMatchingEngine('data_cleaned_final.csv')
    
    # ========== TEST 1: Software Engineer ==========
    print("\n" + "="*80)
    print("TEST 1: Software Engineer - California")
    print("="*80 + "\n")
    
    profile1 = {
        'desired_role': 'Software Engineer',
        'location': 'California',
        'skills': ['python', 'react', 'aws', 'docker'],
        'min_salary': 100000
    }
    
    recs1 = engine.get_recommendations(profile1, top_n=5, min_score=30)
    
    if len(recs1) > 0:
        print(" TOP 3 RECOMMANDATIONS:\n")
        for i, (_, job) in enumerate(recs1.head(3).iterrows(), 1):
            print(f"\n{i}.")
            engine.print_job(job, show_score=True, show_debug=True, profile=profile1)
    else:
        print(" !!!!!Aucune recommandation")
        print(" Élargir la localisation ou réduire le salaire\n")
    
    # ========== TEST 2: Data Analyst ==========
    print("\n" + "="*80)
    print("TEST 2: Data Analyst - United States")
    print("="*80 + "\n")
    
    profile2 = {
        'desired_role': 'Analyst',
        'location': 'United States',
        'skills': ['python', 'sql', 'communication'],
        'min_salary': 70000
    }
    
    recs2 = engine.get_recommendations(profile2, top_n=10, min_score=30)
    
    if len(recs2) > 0:
        print(f" Score moyen: {recs2['match_score'].mean():.1f}%")
        print(f" Salaire moyen: ${recs2['salary_normalized'].mean():,.0f}\n")
        
        print("🏆 TOP 3 RECOMMANDATIONS:\n")
        for i, (_, job) in enumerate(recs2.head(3).iterrows(), 1):
            print(f"\n{i}.")
            engine.print_job(job, show_score=True, show_debug=True, profile=profile2)
    
    # ========== ANALYTICS ==========
    print("\n\n" + "="*80)
    print(" ANALYTICS DU MARCHÉ")
    print("="*80 + "\n")
    
    analytics = engine.get_analytics()
    
    print(f"  Vue d'ensemble:")
    print(f"   • Total: {analytics['total']} offres")
    print(f"   • Remote: {analytics['remote']} ({analytics['remote']/analytics['total']*100:.1f}%)")
    print(f"   • Salaires valides: {analytics['valid_salaries']} ({analytics['valid_salaries']/analytics['total']*100:.1f}%)")
    
    print(f"\n🔝 Top 5 Compétences:")
    for i, skill in enumerate(analytics['top_skills'][:5], 1):
        cat = skill['category'] or 'autre'
        print(f"   {i}. {skill['skill']:<20} ({cat:<15}) → {skill['count']:>3} offres")
    
    print(f"\n Top 5 Salaires:")
    for i, sal in enumerate(analytics['top_salaries'][:5], 1):
        print(f"   {i}. {sal['role']:<20} → ${sal['avg']:>8,} (n={sal['count']})")
    
    print(f"\n Top 5 Localisations:")
    for i, loc in enumerate(analytics['top_locations'][:5], 1):
        pct = (loc['count'] / analytics['total']) * 100
        print(f"   {i}. {loc['location']:<45} → {loc['count']:>3} ({pct:>4.1f}%)")
    
    # Export
    print("\n\n" + "="*80)
    print(" EXPORT")
    print("="*80)
    
    with open('analytics.json', 'w', encoding='utf-8') as f:
        json.dump(analytics, f, indent=2, ensure_ascii=False)
    print(" analytics.json")
    
    if len(recs2) > 0:
        recs2.to_csv('recommendations.csv', index=False)
        print(" recommendations.csv")
    
    print("\n Système prêt !")
    print("="*80)


if __name__ == "__main__":
    main()