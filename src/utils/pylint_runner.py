import subprocess

def run_pylint(filepath: str) -> str:
    try:
        result = subprocess.run(
            ["pylint", filepath, "--disable=R,C"],  # désactive les remarques de style trop générales
            capture_output=True,
            text=True
        )
        return result.stdout
    except Exception as e:
        return f"❌ Erreur Pylint: {e}"
