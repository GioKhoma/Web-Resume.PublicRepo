from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from web_resume.resume_app.models import Profile
from faker import Faker
import random

from allauth.account.models import EmailAddress

class Command(BaseCommand):
    help = 'Create giokhomaa@gmail.com user and 15 random users with followers/followings'

    def handle(self, *args, **kwargs):
        fake = Faker()
        User = get_user_model()

        # Get or create giokhoma user
        giokhoma_user, created = User.objects.get_or_create(email="giokhomaa@gmail.com")
        if created:
            giokhoma_user.set_password("Ragaca123")
            giokhoma_user.is_active = True
            giokhoma_user.save()
            self.stdout.write(self.style.SUCCESS("Created user giokhomaa@gmail.com"))
        else:
            self.stdout.write(self.style.WARNING("User giokhomaa@gmail.com already exists"))

        EmailAddress.objects.get_or_create(
            user=giokhoma_user,
            email=giokhoma_user.email,
            defaults={"verified": True, "primary": True}
        )

        giokhoma_profile = Profile.objects.get(user=giokhoma_user)

        created_profiles = []

        # Create 15 random users
        for _ in range(15):
            email = fake.unique.email()
            user, created = User.objects.get_or_create(email=email)
            if created:
                user.set_password("admin")
                user.is_active = True
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Created user {email}"))
            else:
                self.stdout.write(self.style.WARNING(f"User {email} already exists"))

            EmailAddress.objects.get_or_create(
                user=user,
                email=user.email,
                defaults={"verified": True, "primary": True}
            )

            profile = Profile.objects.get(user=user)
            # Update profile with fake first and last names
            profile.first_name = fake.first_name()
            profile.last_name = fake.last_name()
            profile.save()

            created_profiles.append(profile)

        # Assign 10 random profiles as followers of giokhoma_profile
        followers = random.sample(created_profiles, min(10, len(created_profiles)))
        for follower_profile in followers:
            follower_profile.following.add(giokhoma_profile)  # follower follows giokhoma

        # Assign giokhoma_profile to follow 5 random other profiles
        others = [p for p in created_profiles if p not in followers]
        following = random.sample(others, min(5, len(others)))
        for followee_profile in following:
            giokhoma_profile.following.add(followee_profile)  # giokhoma follows them

        self.stdout.write(self.style.SUCCESS("Followers and following relationships created successfully."))
