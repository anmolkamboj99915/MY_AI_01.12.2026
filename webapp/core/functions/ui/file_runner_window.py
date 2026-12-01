from core.main_course.smart_executor.smart_executor import run_file
from core.functions.preview.auto_healer import fix_project


def run_selected_file(file_path, components, context):
    result = run_file(file_path)

    if not result:
        print("❌ Execution failed: no result returned")
        return

    if not hasattr(result, "returncode"):
        print("❌ Invalid execution result")
        return

    if result.returncode != 0:
        print("⚠ Error → fixing...")

        error_message = str(getattr(result, "stderr", "") or "")

        fix_project(
            components,
            file_path,
            context,
            error_message=error_message
        )

        print("🔁 Retrying...")

        retry_result = run_file(file_path)

        if not retry_result or not hasattr(retry_result, "returncode"):
            print("❌ Retry execution failed")
            return

        if retry_result.returncode != 0:
            print("❌ Retry failed")
        else:
            print("✅ Execution successful after fix")
    else:
        print("✅ Execution successful")