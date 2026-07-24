from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from ..models import LeaveRequest


@shared_task
def send_leave_approved_email_task(leave_request_id):
    """Bu vazifa email jo'natadi VA is_sent bayrog'ini True qiladi."""
    try:
        leave_request = LeaveRequest.objects.select_related('employee__user').get(id=leave_request_id)
        user = leave_request.employee.user
        
        if not user or not user.email:
            return "User email not found"

        subject = "Ваша заявка на отпуск одобрена!"
        message = (
            f"Здравствуйте, {user.first_name}!\n\n"
            f"Ваша заявка на отпуск с {leave_request.start_date} по {leave_request.end_date} была успешно одобрена."
        )
        
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        
        # Обновляем флаг is_sent через .update() для максимальной оптимизации
        LeaveRequest.objects.filter(pk=leave_request_id).update(is_sent=True)
        
        print(f"DEBUG: Leave request {leave_request_id} email sent and is_sent set to True.")
        return True
        
    except LeaveRequest.DoesNotExist:
        return "Leave request not found"