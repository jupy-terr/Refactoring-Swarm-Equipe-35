import subprocess
from src.utils.logger import log_experiment, ActionType

class Judge:
    def __init__(self, target_dir):
        self.target_dir = target_dir

    def evaluate(self):
        print("⚖️ Vérification avec Pytest...")

        try:
            # Lancer pytest sur le dossier cible
            result = subprocess.run(
                ["pytest", self.target_dir, "-q"],
                capture_output=True,
                text=True
            )

            # Récupérer sortie et statut
            output = result.stdout + result.stderr
            success = result.returncode == 0

            # Log obligatoire
            log_experiment(
                agent_name="Judge",
                model_used="pytest",
                action=ActionType.EVALUATION,
                details={
                    "target_dir": self.target_dir,
                    "input_prompt": f"Pytest sur {self.target_dir}",
                    "output_response": output,
                    "tests_passed": success
                },
                status="SUCCESS" if success else "FAILURE"
            )

            # Affichage console
            if success:
                print("✅ Tous les tests sont passés !")
            else:
                print("❌ Certains tests ont échoué.")
                print(output)

        except Exception as e:
            log_experiment(
                agent_name="Judge",
                model_used="pytest",
                action=ActionType.EVALUATION,
                details={"error": str(e)},
                status="ERROR"
            )
            print(f"⚠️ Erreur lors de l'exécution de Pytest : {e}")
