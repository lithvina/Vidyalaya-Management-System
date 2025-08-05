from django.core.management.base import BaseCommand
from django.db import connection
from django.contrib.auth.hashers import make_password

class Command(BaseCommand):
    help = "Creates an admin user using Django's secure hasher"

    def handle(self, *args, **kwargs):
        username = "admin"
        password = "admin1234"
        hashed_password = make_password(password)  # Secure!

        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO custom_admin_users (username, password) VALUES (%s, %s)",
                [username, hashed_password]
            )

        self.stdout.write(self.style.SUCCESS("Secure admin user created successfully!"))
