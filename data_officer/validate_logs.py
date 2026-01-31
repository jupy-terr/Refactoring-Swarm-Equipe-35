#!/usr/bin/env python3
"""
Script de validation des logs - Data Officer
Valide que les logs sont complets et conformes au schéma attendu.
"""

import json
import os
import sys
from datetime import datetime
from enum import Enum

class ActionType(str, Enum):
    """Enumération officielle des actions"""
    ANALYSIS = "CODE_ANALYSIS"
    GENERATION = "CODE_GEN"
    DEBUG = "DEBUG"
    FIX = "FIX"
    STARTUP = "STARTUP"
    EVALUATION = "EVALUATION"

def find_log_file():
    """Trouve le fichier de logs"""
    possible_paths = [
        "logs/experiment_data.json",          # Racine du projet
        "../logs/experiment_data.json",       # Depuis data_officer/
        "./logs/experiment_data.json",        # Chemin relatif
        "experiment_data.json"                # Directement
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return os.path.abspath(path)
    
    return None

def validate_log_file(log_file_path=None):
    """
    Valide le fichier de logs selon les critères du TP
    
    Retourne: (is_valid, errors, warnings)
    """
    errors = []
    warnings = []
    
    # Trouver le fichier de logs
    if log_file_path is None:
        log_file_path = find_log_file()
    
    if log_file_path is None:
        errors.append("❌ Fichier de logs introuvable")
        # Ajouter où on a cherché
        errors.append("Cherché dans:")
        errors.append("  - logs/experiment_data.json")
        errors.append("  - ../logs/experiment_data.json")
        errors.append("  - ./logs/experiment_data.json")
        return False, errors, warnings
    
    print(f"📄 Fichier de logs trouvé: {log_file_path}")
    
    if not os.path.exists(log_file_path):
        errors.append(f"❌ Fichier de logs '{log_file_path}' introuvable")
        return False, errors, warnings
    
    try:
        with open(log_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        errors.append(f"❌ JSON invalide dans {log_file_path}: {e}")
        return False, errors, warnings
    except Exception as e:
        errors.append(f"❌ Erreur de lecture: {e}")
        return False, errors, warnings
    
    # Vérifications
    if not isinstance(data, list):
        errors.append("❌ Les logs doivent être une liste d'entries")
        return False, errors, warnings
    
    if len(data) == 0:
        warnings.append("⚠️  Le fichier de logs est vide")
        return True, errors, warnings
    
    # Vérifier chaque entrée
    required_fields = ["id", "timestamp", "agent", "model", "action", "details", "status"]
    valid_actions = [a.value for a in ActionType]
    valid_statuses = ["SUCCESS", "FAILURE", "ERROR"]
    
    agent_counts = {}
    
    for i, entry in enumerate(data):
        # Vérifier les champs obligatoires
        for field in required_fields:
            if field not in entry:
                errors.append(f"❌ Entry {i}: champ '{field}' manquant")
        
        # Vérifier le format de l'ID
        if "id" in entry and not isinstance(entry["id"], str):
            errors.append(f"❌ Entry {i}: 'id' doit être une chaîne de caractères")
        
        # Vérifier le timestamp
        if "timestamp" in entry:
            try:
                datetime.fromisoformat(entry["timestamp"].replace('Z', '+00:00'))
            except ValueError:
                errors.append(f"❌ Entry {i}: timestamp invalide '{entry['timestamp']}'")
        
        # Vérifier l'action
        if "action" in entry:
            if entry["action"] not in valid_actions:
                errors.append(f"❌ Entry {i}: action invalide '{entry['action']}'")
        
        # Vérifier le status
        if "status" in entry and entry["status"] not in valid_statuses:
            warnings.append(f"⚠️  Entry {i}: status inattendu '{entry['status']}'")
        
        # Vérifier les détails pour les actions critiques
        if "details" in entry and "action" in entry:
            details = entry["details"]
            action = entry["action"]
            
            # Actions qui nécessitent input_prompt et output_response
            if action in ["CODE_ANALYSIS", "CODE_GEN", "DEBUG", "FIX"]:
                if "input_prompt" not in details:
                    errors.append(f"❌ Entry {i}: 'input_prompt' manquant pour l'action {action}")
                if "output_response" not in details:
                    errors.append(f"❌ Entry {i}: 'output_response' manquant pour l'action {action}")
        
        # Compter les actions par agent
        if "agent" in entry:
            agent = entry["agent"]
            agent_counts[agent] = agent_counts.get(agent, 0) + 1
    
    # Vérifications globales
    if agent_counts:
        print("\n📊 Statistiques des logs:")
        for agent, count in agent_counts.items():
            print(f"  {agent}: {count} actions")
    
    # Vérifier qu'on a au moins un agent de chaque type
    expected_agents = ["Auditor", "Fixer", "Judge"]
    for agent in expected_agents:
        if agent not in agent_counts:
            warnings.append(f"⚠️  Aucune action enregistrée pour l'agent '{agent}'")
    
    return len(errors) == 0, errors, warnings

def main():
    """Point d'entrée principal"""
    print("🔍 VALIDATION DES LOGS - Data Officer")
    print("=" * 50)
    
    is_valid, errors, warnings = validate_log_file()
    
    # Afficher les résultats
    if warnings:
        print("\n⚠️  AVERTISSEMENTS:")
        for warning in warnings:
            print(f"  {warning}")
    
    if errors:
        print("\n❌ ERREURS:")
        for error in errors:
            print(f"  {error}")
        print(f"\n❌ Validation ÉCHOUÉE ({len(errors)} erreurs)")
        return 1
    else:
        print("\n✅ Validation RÉUSSIE!")
        print("   Le fichier de logs est conforme au schéma attendu.")
        return 0

if __name__ == "__main__":
    sys.exit(main())