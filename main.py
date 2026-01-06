import argparse
import sys
import os
from dotenv import load_dotenv

# Import du logger et des agents
from src.utils.logger import log_experiment, ActionType
from src.agents.auditor import Auditor
from src.agents.fixer import Fixer
from src.agents.judge import Judge

# Charger les variables d'environnement (.env)
load_dotenv()

def main():
    # --- 1. Lecture des arguments CLI ---
    parser = argparse.ArgumentParser()
    parser.add_argument("--target_dir", type=str, required=True)
    args = parser.parse_args()

    # --- 2. Vérification du dossier cible ---
    if not os.path.exists(args.target_dir):
        print(f"❌ Dossier {args.target_dir} introuvable.")
        sys.exit(1)

    print(f"🚀 DEMARRAGE SUR : {args.target_dir}")

    # --- 3. Log du démarrage ---
    log_experiment(
        agent_name="System",
        model_used="bootstrap",
        action=ActionType.STARTUP,
        details={"message": f"Target: {args.target_dir}"},
        status="SUCCESS"
    )

    # --- 4. Lancement des agents ---
    # Auditor : analyse avec Pylint
    auditor = Auditor(args.target_dir)
    issues = auditor.analyze()

    # Fixer : applique des corrections
    fixer = Fixer(args.target_dir)
    fixer.apply_fixes(issues)

    # Judge : relance Pytest pour valider (à activer plus tard)
    judge = Judge(args.target_dir)
    judge.evaluate()

    # --- 5. Fin de mission ---
    print("✅ MISSION_COMPLETE")

if __name__ == "__main__":
    main()
