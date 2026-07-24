from django.contrib import admin
from .models import Employee,LeaveRequest,Skill
# Register your models here.


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name','created_at','updated_at']
    search_fields = ['name']
    list_filter = ['created_at','updated_at']


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['user','display_skills','position','is_deleted','hired_date','created_at','updated_at']
    search_fields = ['skills','position']
    filter_horizontal = ['skills']
    list_filter = ['hired_date','created_at','updated_at']


    def get_queryset(self, request):
        query = super().get_queryset(request)
        return query.select_related('user').prefetch_related('skills')


    @admin.display(description='Skills')
    def display_skills(self,obj):
        skills = [skill.name for skill in obj.skills.all()]
        return ", ".join(skills) if skills else "-"

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ['employee','comment','status','is_sent','start_date','end_date','created_at','updated_at']
    search_fields = ['comment']
    list_filter = ['status','start_date','end_date','created_at','updated_at']


