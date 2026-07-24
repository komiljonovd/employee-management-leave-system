from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
# Create your models here.

User = get_user_model()


class NonDeleted(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)
    

class SoftDelete(models.Model):
    is_deleted=models.BooleanField(default=False)
    everything = models.Manager()
    objects = NonDeleted()

    def delete(self):
        self.is_deleted = True
        self.save()

    def restore(self):
        self.is_deleted = False
        self.save()


    class Meta:
        abstract = True


class Skill(models.Model):
    name = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    class Meta:
        db_table ='skill'
        verbose_name = 'skill'
        verbose_name_plural ='skills'


class Employee(SoftDelete):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='employee')
    skills = models.ManyToManyField(Skill,related_name='employee_skills',blank=True)
    position = models.CharField(max_length=128)          
    hired_date = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.user.full_name


    class Meta:
        db_table = 'employee'
        verbose_name = 'employee'
        verbose_name_plural ='employees'
        ordering = ['-created_at']  


class LeaveStatus(models.TextChoices):
    PENDING = 'PENDING', _('Pending')
    APPROVED = 'APPROVED', _('Approved')
    REJECTED = 'REJECTED', _('Rejected')


class LeaveRequest(models.Model):
    employee = models.ForeignKey(Employee,on_delete=models.CASCADE,related_name='leaves')
    start_date = models.DateField()
    end_date = models.DateField()
    comment = models.CharField(max_length=256)
    status = models.CharField(max_length=20,choices=LeaveStatus.choices,default=LeaveStatus.PENDING)
    is_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.employee.user.full_name} - {self.start_date} / {self.end_date} ({self.status})"
    
    class Meta:
        db_table = 'leave'
        verbose_name = 'leave'
        verbose_name_plural = 'leaves'
        ordering = ['-created_at']  

    

