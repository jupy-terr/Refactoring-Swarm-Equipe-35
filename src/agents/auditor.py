import os
from src.utils.pylint_runner import run_pylint
from src.utils.logger import log_experiment, ActionType

class Auditor:
    def __init__(self, target_dir):
        self.target_dir = target_dir

    def analyze(self):
        issues = {}
        for file in os.listdir(self.target_dir):
            if file.endswith(".py"):
                filepath = os.path.join(self.target_dir, file)
                print(f"🔎 Analyse de {filepath}...")
                result = run_pylint(filepath)
                issues[filepath] = result

                # ✅ Calcul du nombre d'erreurs AVANT le log
                lines = result.splitlines()
                issues_found = sum(
                    1 for line in lines
                    if any(code in line for code in ["E", "W", "C"]) and ":" in line
                )
                # Log obligatoire
                log_experiment(
                    agent_name="Auditor",
                    model_used="pylint",
                    action=ActionType.ANALYSIS,
                    details={
                        "file_analyzed": filepath,
                        "input_prompt": f"Analyse du fichier {filepath}",
                        "output_response": result,
                        "issues_found": issues_found
                    },
                    status="SUCCESS"
                )
        return issues
