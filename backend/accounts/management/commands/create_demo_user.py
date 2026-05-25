from django.core.management.base import BaseCommand

from accounts.models import Tenant, User


class Command(BaseCommand):
    help = "Create a tenant-linked demo analyst for local development."

    def handle(self, *args, **options):
        tenant, _ = Tenant.objects.get_or_create(
            domain="demo.esgbreathe.local",
            defaults={"name": "Demo ESG Co"},
        )
        user, created = User.objects.get_or_create(
            username="analyst",
            defaults={"tenant": tenant, "email": "analyst@example.com"},
        )
        user.tenant = tenant
        user.email = "analyst@example.com"
        user.set_password("password123")
        user.save()

        action = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{action} demo user analyst / password123"))

