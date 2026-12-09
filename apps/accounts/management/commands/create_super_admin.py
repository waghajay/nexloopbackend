from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import AdminProfile

User = get_user_model()

class Command(BaseCommand):
    help = "Create a Super Admin user securely."

    def add_arguments(self, parser):
        parser.add_argument("--email", type=str, required=True, help="Super Admin Email")
        parser.add_argument("--password", type=str, required=True, help="Super Admin Password")
        parser.add_argument("--first_name", type=str, default="Super", help="First Name")
        parser.add_argument("--last_name", type=str, default="Admin", help="Last Name")

    def handle(self, *args, **options):
        email = options["email"]
        password = options["password"]

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.ERROR(f"User with email {email} already exists."))
            return

        user = User.objects.create_superuser(
            email=email,
            password=password,
            first_name=options["first_name"],
            last_name=options["last_name"],
            role="admin"
        )

        AdminProfile.objects.create(user=user, admin_level="super_admin")

        self.stdout.write(self.style.SUCCESS(f"Super Admin {email} created successfully!"))