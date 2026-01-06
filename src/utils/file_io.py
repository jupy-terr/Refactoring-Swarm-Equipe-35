import os

def read_file(filepath: str) -> str:
    if not filepath.startswith("sandbox"):
        raise PermissionError("❌ Interdiction de lire en dehors du dossier sandbox.")
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def write_file(filepath: str, content: str):
    if not filepath.startswith("sandbox"):
        raise PermissionError("❌ Interdiction d'écrire en dehors du dossier sandbox.")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
