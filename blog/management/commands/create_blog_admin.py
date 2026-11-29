from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create a staff account that can post, edit, and delete blog posts only"

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--email", required=True)
        parser.add_argument("--password", required=True)

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"]
        email = options["email"]
        password = options["password"]

        user, created = User.objects.get_or_create(username=username, defaults={"email": email})
        user.email = email
        user.is_staff = True
        user.is_superuser = False
        user.set_password(password)
        user.save()

        permissions = Permission.objects.filter(
            content_type__app_label__in=("blog", "core"),
            codename__in=(
                "view_blogpost", "add_blogpost", "change_blogpost", "delete_blogpost",
                "view_course", "add_course", "change_course", "delete_course",
            ),
        )
        user.user_permissions.set(permissions)

        action = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{action} blog administrator: {username}"))
