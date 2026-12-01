import subprocess
import sys

def run_file(file_path):
    try:
        result = subprocess.run(
            [sys.executable, file_path],
            capture_output=True,
            text=True
        )
        return result
    except Exception as e:
        return {"error": str(e)}


def run_django(project_root):
    try:
        return subprocess.Popen(
            [sys.executable, "manage.py", "runserver"],
            cwd=project_root
        )
    except Exception as e:
        return {"error": str(e)}