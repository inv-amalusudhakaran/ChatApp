"""Create a fixed demo user for local testing (run once after migrate)."""
from django.core.management.base import BaseCommand

from accounts.models import User

DEMO_EMAIL = 'chatdemo@local.test'
DEMO_PASSWORD = 'ChatDemo2025!'
DEMO_NAME = 'Demo User'


class Command(BaseCommand):
    help = 'Create demo login user (idempotent).'

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(
            email=DEMO_EMAIL,
            defaults={'name': DEMO_NAME},
        )
        if not created:
            self.stdout.write(self.style.WARNING(f'User already exists: {DEMO_EMAIL}'))
        user.name = DEMO_NAME
        user.set_password(DEMO_PASSWORD)
        user.is_active = True
        user.save()
        self.stdout.write(self.style.SUCCESS('Demo user ready. Use these to sign in:'))
        self.stdout.write(f'  Email:    {DEMO_EMAIL}')
        self.stdout.write(f'  Password: {DEMO_PASSWORD}')
