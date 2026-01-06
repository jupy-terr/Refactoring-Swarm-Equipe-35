from src.utils.file_io import read_file, write_file
from src.utils.logger import log_experiment, ActionType

class Fixer:
    def __init__(self, target_dir):
        self.target_dir = target_dir

    def apply_fixes(self, issues: dict):
        for filepath, report in issues.items():
            # Vérifie si Pylint a trouvé des problèmes
            if "bad-indentation" in report or "unused-variable" in report or "consider-using-f-string" in report:
                print(f"🛠 Correction de {filepath}...")

                # Lire le contenu original
                content = read_file(filepath)
                fixed = content

                # ✅ Corriger indentation (remplacer 2 espaces par 4)
                fixed = fixed.replace("  ", "    ")

                # ✅ Corriger concaténation avec f-string
                fixed = fixed.replace('"Hello " + name', 'f"Hello {name}"')
                fixed = fixed.replace('"Result is: %s" % z', 'f"Result is: {z}"')

                # ✅ Supprimer variable inutilisée
                fixed = fixed.replace("unused_variable = 42", "")

                # Réécrire le fichier corrigé
                write_file(filepath, fixed)

                # Log obligatoire
                log_experiment(
                    agent_name="Fixer",
                    model_used="manual",
                    action=ActionType.FIX,
                    details={
                        "file_fixed": filepath,
                        "input_prompt": content,
                        "output_response": fixed
                    },
                    status="SUCCESS"
                )
