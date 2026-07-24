from ..models import LeaveRequest,LeaveStatus
from rest_framework import serializers
from django.utils import timezone


class LeaveSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField(source = 'employee.user.full_name')
    email = serializers.ReadOnlyField(source = 'employee.user.email')

    class Meta: 
        model = LeaveRequest
        fields = ['id','employee','full_name','email','start_date','end_date','comment','status']


    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')

        if request and request.user and request.user.is_authenticated:
            role = getattr(request.user, 'role', None)
            print(role)

            if role == 'EMPLOYEE':
                fields['status'].read_only=True

            if role == 'HR':
                for field_name in fields:
                    if field_name != 'status':
                        fields[field_name].read_only = True

        return fields
    
    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if start_date and end_date:
            if end_date <= start_date:
                raise serializers.ValidationError({
                    "end_date": "Дата окончания должна быть больше даты начала."
                })

            if self.instance is None and start_date < timezone.now().date():
                raise serializers.ValidationError({
                    "start_date": "Нельзя указывать дату из прошлого."
                })

        return data

    def validate_status(self, value):
        if value not in [LeaveStatus.PENDING, LeaveStatus.APPROVED, LeaveStatus.REJECTED]:
            raise serializers.ValidationError("Недопустимое значение статуса отпуска.")
        return value