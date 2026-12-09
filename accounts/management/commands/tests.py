"""Compatibility alias for Django's built-in ``test`` command."""

from django.core.management.commands.test import Command as DjangoTestCommand


class Command(DjangoTestCommand):
    help = "Run the project's tests (alias for Django's test command)."
