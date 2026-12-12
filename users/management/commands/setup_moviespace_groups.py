from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from actors.models import Actor
from movies.models import Movie, Review


class Command(BaseCommand):
    help = "Set up MovieSpace Editors and Moderators, or manage group membership."

    def add_arguments(self, parser):
        parser.add_argument("--add", metavar="USERNAME")
        parser.add_argument("--remove", metavar="USERNAME")
        parser.add_argument("--check", metavar="USERNAME")
        parser.add_argument("--group", choices=("Editors", "Moderators"))
        parser.add_argument("--list", action="store_true")

    def handle(self, *args, **options):
        members_actions = [options["add"], options["remove"], options["check"]]
        if sum(bool(v) for v in members_actions) > 1:
            raise CommandError("Choose only one of --add, --remove, or --check.")
        if any(members_actions) and not options["group"]:
            raise CommandError("--group Editors or --group Moderators is required.")

        with transaction.atomic():
            editors, _ = Group.objects.get_or_create(name="Editors")
            moderators, _ = Group.objects.get_or_create(name="Moderators")

            editor_permissions = []
            for model in (Movie, Actor):
                content_type = ContentType.objects.get_for_model(model)
                for action in ("view", "add", "change", "delete"):
                    editor_permissions.append(
                        Permission.objects.get(
                            content_type=content_type,
                            codename=f"{action}_{model._meta.model_name}",
                        )
                    )
            editors.permissions.set(editor_permissions)
            review_type = ContentType.objects.get_for_model(Review)
            review_delete = Permission.objects.get(
                content_type=review_type, codename="delete_review"
            )
            moderators.permissions.set([review_delete])

            self.stdout.write(self.style.SUCCESS(
                "Groups synced: Editors (view/add/change/delete movies and actors); "
                "Moderators (delete reviews only)."
            ))

            username = options["add"] or options["remove"] or options["check"]
            if username:
                User = get_user_model()
                try:
                    user = User.objects.get(username=username)
                except User.DoesNotExist:
                    raise CommandError(f"User not found: {username}")
                group = editors if options["group"] == "Editors" else moderators
                if options["add"]:
                    user.groups.add(group)
                    self.stdout.write(self.style.SUCCESS(f"Added {username} to {group.name}."))
                elif options["remove"]:
                    user.groups.remove(group)
                    self.stdout.write(self.style.SUCCESS(f"Removed {username} from {group.name}."))
                else:
                    exists = user.groups.filter(pk=group.pk).exists()
                    self.stdout.write(f"{username} in {group.name}: {exists}")

            if options["list"]:
                for group in (editors, moderators):
                    names = list(group.user_set.order_by("username").values_list("username", flat=True))
                    self.stdout.write(f"{group.name}: {', '.join(names) if names else '(empty)'}")
