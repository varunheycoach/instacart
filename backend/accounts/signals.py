from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, CustomerProfile, DeliveryPartnerProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.role == 'CUSTOMER':
            CustomerProfile.objects.get_or_create(user=instance)
        elif instance.role == 'DELIVERY_PARTNER':
            DeliveryPartnerProfile.objects.get_or_create(user=instance)
