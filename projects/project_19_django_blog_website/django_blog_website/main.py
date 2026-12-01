import os
import sys
from django.core.management import execute_from_command_line

def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_blog_website.config.settings')
    try:
        execute_from_command_line(sys.argv)
    except Exception as e:
        print(f"Error running Django application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()