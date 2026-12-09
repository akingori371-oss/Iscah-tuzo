#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path
import site


# Make the project virtual environment's packages available when ``python``
# resolves to a system interpreter instead of env\Scripts\python.exe.
project_venv_packages = Path(__file__).resolve().parent / 'env' / 'Lib' / 'site-packages'
if project_venv_packages.is_dir():
    site.addsitedir(str(project_venv_packages))


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
