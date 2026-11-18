#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "spendly.settings")
    from django.core.management import execute_from_command_line # pyright: ignore[reportMissingModuleSource]
    execute_from_command_line(sys.argv)
