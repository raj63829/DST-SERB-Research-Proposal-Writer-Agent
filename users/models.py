from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """
    Extends Django's built-in User model with fields relevant to a
    researcher using the DST/SERB Proposal Writer Agent.

    Django's built-in auth system already provides secure password
    hashing, session-based login/logout, and password-reset tooling,
    which satisfies Module 1 (User Authentication) of the project
    specification without re-implementing security-sensitive code.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    institution = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=255, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=User)
def create_or_save_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()

