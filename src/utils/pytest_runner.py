import subprocess
def run_pytest(directory):
    result = subprocess.run(["pytest", directory, "-q"], capture_output=True, text=True)
    return result.stdout
