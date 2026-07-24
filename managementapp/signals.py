from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import LeaveRequest, LeaveStatus
from .celery.send_email import send_leave_approved_email_task


@receiver(post_save, sender=LeaveRequest)
def trigger_leave_approval_email(sender, instance, created, **kwargs):
    """Ариза сақланганда статус APPROVED бўлса, Celery задачасини ишга туширади."""
    if created:
        return

    # Статус тасдиқланган ва хат ҳали юборилмаган бўлсагина ишга тушади
    if instance.status == LeaveStatus.APPROVED and not instance.is_sent:
        send_leave_approved_email_task.delay(instance.id)
        print(instance)