#!/usr/bin/env python3
"""
Script de test du système de logs - Data Officer
Teste que le logging fonctionne correctement.
"""

import os
import sys
import json
import tempfile
import shutil
from pathlib import Path

def test_logging_system():
    """
    Teste le système de logging avec un fichier temporaire
    """
    print("🧪 TEST DU SYSTÈME DE LOGGING - Data Officer")
    print("=" * 50)
    
    # 1. Chercher logger.py dans plusieurs emplacements possibles
    possible_paths = [
        "src/utils/logger.py",
        "utils/logger.py", 
        "logger.py",
        "../src/utils/logger.py",
        "../../src/utils/logger.py"
    ]
    
    logger_path = None
    for path in possible_paths:
        if os.path.exists(path):
            logger_path = Path(path)
            print(f"✅ logger.py trouvé: {path}")
            break
    
    if not logger_path:
        print("❌ logger.py introuvable. Cherché dans:")
        for path in possible_paths:
            print(f"  - {path}")
        return False
    
    # 2. Créer un dossier temporaire pour le test
    temp_dir = tempfile.mkdtemp(prefix="logging_test_")
    temp_file = os.path.join(temp_dir, "test.py")
    
    # Créer un fichier Python simple pour tester
    with open(temp_file, "w") as f:
        f.write("def test():\n    return 42\n")
    
    print(f"📁 Dossier de test créé: {temp_dir}")
    
    # 3. Sauvegarder les anciens logs
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    log_file = logs_dir / "experiment_data.json"
    if log_file.exists():
        backup = logs_dir / f"experiment_data_backup_test.json"
        shutil.copy(log_file, backup)
        print(f"📦 Logs existants sauvegardés: {backup}")
    
    # 4. Tester l'import et le logging
    try:
        # Ajouter le chemin parent au PYTHONPATH
        project_root = Path.cwd()
        sys.path.insert(0, str(project_root))
        
        # Importer le logger
        from logger import log_experiment, ActionType
        
        # Tester une entrée simple
        log_experiment(
            agent_name="DataOfficerTest",
            model_used="test",
            action=ActionType.ANALYSIS,
            details={
                "input_prompt": "Test du système de logging",
                "output_response": "Test réussi",
                "test_file": temp_file
            },
            status="SUCCESS"
        )
        
        print("✅ Logging testé avec succès")
        
        # 5. Vérifier que le fichier a été créé
        if not log_file.exists():
            print("❌ Fichier de logs non créé")
            return False
        
        print(f"✅ Fichier de logs créé: {log_file}")
        
        # 6. Vérifier le contenu
        with open(log_file, 'r') as f:
            content = f.read().strip()
            if not content:
                print("❌ Fichier de logs vide")
                return False
            
            data = json.loads(content)
            if not isinstance(data, list):
                print("❌ Les logs ne sont pas une liste")
                return False
            
            if len(data) == 0:
                print("❌ Liste de logs vide")
                return False
            
            last_entry = data[-1]
            if last_entry.get('agent') != 'DataOfficerTest':
                print("❌ La dernière entrée n'est pas celle du test")
                return False
            
            print(f"✅ {len(data)} entrées dans les logs")
            print(f"✅ Dernière entrée: {last_entry.get('agent')} - {last_entry.get('action')}")
        
        # 7. Vérifier le format JSON
        try:
            with open(log_file, 'r') as f:
                json.load(f)
            print("✅ Format JSON valide")
        except json.JSONDecodeError as e:
            print(f"❌ JSON invalide: {e}")
            return False
        
        # 8. Nettoyer (optionnel - garder les logs pour analyse)
        print(f"\n🧹 Nettoyage du dossier de test...")
        shutil.rmtree(temp_dir)
        print(f"✅ Dossier de test supprimé")
        
        print(f"\n🎉 TEST RÉUSSI!")
        print("Le système de logging fonctionne correctement.")
        
        return True
        
    except Exception as e:
        print(f"❌ ERREUR pendant le test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Nettoyer le dossier temporaire en cas d'erreur
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

def main():
    """Point d'entrée principal"""
    success = test_logging_system()
    
    if success:
        print(f"\n✅ Le système est prêt pour la validation des logs")
        print(f"   Utilisez: python validate_logs.py")
        return 0
    else:
        print(f"\n❌ Problèmes détectés - vérifiez le système de logging")
        return 1

if __name__ == "__main__":
    sys.exit(main())