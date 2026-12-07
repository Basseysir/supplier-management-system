import os

from django.core.management.base import BaseCommand, CommandError
from accounts.models import User


class Command(BaseCommand):
    help = 'Create the initial production administrator account.'

    def handle(self, *args, **options):
        username = os.getenv('SUPPLIERHUB_ADMIN_USERNAME')
        email = os.getenv('SUPPLIERHUB_ADMIN_EMAIL')
        password = os.getenv('SUPPLIERHUB_ADMIN_PASSWORD')

        if not all([username, email, password]):
            self.stdout.write(
                self.style.WARNING(
                    'Administrator setup variables not provided. Skipping.'
                )
            )
            return

        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(
                    'An account with this username already exists. No changes made.'
                )
            )
            return

        if User.objects.filter(email=email).exists():
            raise CommandError('An account with this email already exists.')

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role='admin'
        )

        self.stdout.write(
            self.style.SUCCESS(
                'Production administrator created successfully.'
            )
        )