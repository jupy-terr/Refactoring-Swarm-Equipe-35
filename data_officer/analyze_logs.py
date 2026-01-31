#!/usr/bin/env python3
"""
Script d'analyse des logs - Data Officer
Produit des statistiques et insights sur l'exécution.
"""

import json
import os
import sys
from datetime import datetime
from collections import Counter

def find_log_file():
    """Trouve le fichier de logs"""
    possible_paths = [
        "logs/experiment_data.json",
        "../logs/experiment_data.json", 
        "./logs/experiment_data.json",
        "experiment_data.json"
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    return None

def analyze_logs(log_file=None):
    if log_file is None:
        log_file = find_log_file()
    """
    Analyse le fichier de logs et produit un rapport
    """
    if not os.path.exists(log_file):
        print("❌ Fichier de logs introuvable")
        return False
    
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print("❌ JSON invalide dans les logs")
        return False
    
    if not data:
        print("⚠️  Aucune donnée dans les logs")
        return True
    
    print("\n📈 ANALYSE DES LOGS - Rapport Data Officer")
    print("=" * 60)
    
    # 1. Statistiques de base
    print(f"\n📊 Statistiques Générales:")
    print(f"  Total des entrées: {len(data)}")
    
    # 2. Par agent
    agents = Counter([entry.get('agent', 'Unknown') for entry in data])
    print(f"\n👥 Actions par agent:")
    for agent, count in agents.most_common():
        print(f"  {agent}: {count} actions")
    
    # 3. Par action
    actions = Counter([entry.get('action', 'Unknown') for entry in data])
    print(f"\n🎯 Types d'actions:")
    for action, count in actions.most_common():
        print(f"  {action}: {count} fois")
    
    # 4. Par status
    statuses = Counter([entry.get('status', 'Unknown') for entry in data])
    print(f"\n✅ Échecs vs Succès:")
    for status, count in statuses.most_common():
        print(f"  {status}: {count}")
    
    # 5. Timeline (si disponible)
    timestamps = []
    for entry in data:
        if 'timestamp' in entry:
            try:
                ts = entry['timestamp']
                if 'Z' in ts:
                    ts = ts.replace('Z', '+00:00')
                timestamps.append(datetime.fromisoformat(ts))
            except:
                pass
    
    if timestamps and len(timestamps) > 1:
        timestamps.sort()
        duration = (timestamps[-1] - timestamps[0]).total_seconds()
        print(f"\n⏱️  Durée totale d'exécution: {duration:.1f} secondes")
        print(f"  Première action: {timestamps[0].strftime('%H:%M:%S')}")
        print(f"  Dernière action: {timestamps[-1].strftime('%H:%M:%S')}")
    
    # 6. Recommandations
    print(f"\n💡 Recommandations du Data Officer:")
    
    if len(data) < 5:
        print("  ⚠️  Très peu d'actions enregistrées - vérifiez le logging")
    
    expected_agents = ["Auditor", "Fixer", "Judge"]
    for agent in expected_agents:
        if agent not in agents:
            print(f"  ⚠️  Agent '{agent}' non détecté dans les logs")
    
    # Calcul du taux de succès
    total_entries = len(data)
    success_count = statuses.get('SUCCESS', 0)
    if total_entries > 0:
        success_rate = (success_count / total_entries) * 100
        if success_rate < 80:
            print(f"  ⚠️  Taux de succès bas: {success_rate:.1f}%")
        else:
            print(f"  ✅ Bon taux de succès: {success_rate:.1f}%")
    
    # 7. Vérification des champs critiques
    print(f"\n🔍 Vérification des données critiques:")
    
    missing_prompts = 0
    for entry in data:
        if entry.get('action') in ['CODE_ANALYSIS', 'FIX']:
            details = entry.get('details', {})
            if 'input_prompt' not in details or 'output_response' not in details:
                missing_prompts += 1
    
    if missing_prompts == 0:
        print("  ✅ Tous les prompts critiques sont présents")
    else:
        print(f"  ⚠️  {missing_prompts} entrées sans prompts critiques")
    
    print(f"\n📄 Chemin des logs: {os.path.abspath(log_file)}")
    print("=" * 60)
    
    return True

def main():
    """Point d'entrée principal"""
    success = analyze_logs()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()