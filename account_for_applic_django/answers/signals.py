from django.db.models.signals import post_delete
from django.dispatch import receiver

from answers.models import Answer


@receiver(post_delete, sender=Answer)
def delete_answer_attachment(sender, instance, **kwargs):
    if instance.attachment:
        instance.attachment.delete(save=False)
