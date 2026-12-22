"""Remove superseded uploads in the same transaction as the admin edit."""

from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from .models import Asset, ProductPhoto, FactoryPhoto


@receiver(post_delete, sender=ProductPhoto)
@receiver(post_delete, sender=FactoryPhoto)
def remove_image(sender, instance, **kwargs):
    if instance.image:
        Asset.objects.filter(pk=instance.image.name).delete()


@receiver(pre_save, sender=ProductPhoto)
@receiver(pre_save, sender=FactoryPhoto)
def replace_image(sender, instance, **kwargs):
    if instance.pk and instance.image and not instance.image._committed:
        old = sender.objects.get(pk=instance.pk)
        remove_image(sender, old)
