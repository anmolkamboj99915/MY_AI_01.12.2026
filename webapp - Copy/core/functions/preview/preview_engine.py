from core.main_course.smart_executor.smart_executor import run_django
from core.functions.preview.error_catcher import extract_error
from core.functions.preview.auto_healer import fix_project
import time


def start_preview(project_path, components, context):
    process = run_django(project_path)

    retry_count = 0
    max_retries = 5

    while True:
        time.sleep(2)

        output = ""
        error = ""

        try:
            if process.stdout:
                output = process.stdout.read().decode(errors="ignore")

            if process.stderr:
                error = process.stderr.read().decode(errors="ignore")
        except Exception:
            pass

        if process.poll() is not None:
            error = error or "Process crashed"

        detected = extract_error(output, error)

        if detected:
            print("⚠ Error detected → fixing...")

            error_message = detected["message"] if isinstance(detected, dict) else str(detected)

            fix_project(
                components,
                project_path,
                context,
                error_message=error_message
            )

            print("🔁 Restarting preview...")

            try:
                if process and process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)
            except Exception:
                pass

            process = run_django(project_path)

            retry_count += 1
            if retry_count > max_retries:
                print("❌ Max retries reached. Stopping preview.")
                break