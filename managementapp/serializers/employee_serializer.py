from ..models import Employee,Skill
from rest_framework import serializers

from django.contrib.auth import get_user_model

User = get_user_model()


class SkillRelatedField(serializers.RelatedField):

    def to_representation(self, value):
        return value.name

    def to_internal_value(self, data):
        print(data)
        clean_name = data.strip().capitalize()
        skills,created = Skill.objects.get_or_create(name=clean_name)
        return skills

class EmployeeSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField(source='user.full_name')
    email = serializers.ReadOnlyField(source='user.email')
    skills = SkillRelatedField(many=True, queryset=Skill.objects.all(), required=False)

    class Meta:
        model = Employee
        fields = ['id','user', 'full_name', 'email', 'is_deleted', 'position', 'skills']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')

        # Безопасно проверяем, есть ли запрос и авторизован ли пользователь
        if request and request.user and request.user.is_authenticated:
            user_role = getattr(request.user, 'role', None)

            if user_role in ['HR','EMPLOYEE']:
                fields['user'] = serializers.HiddenField(default=serializers.CurrentUserDefault())
                fields.pop('is_deleted', None)  # Безопасное удаление ключа
            elif user_role == 'ADMIN':
                fields['user'] = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

        return fields

    def validate(self, attrs):
        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated:
            user_role = getattr(request.user, 'role', None)
            
            # Определяем, для какого юзера создается/изменяется профиль
            target_user = attrs.get('user') if (user_role == 'ADMIN' or request.user.is_staff) else request.user
            
            # Проверяем, существует ли уже профиль для этого пользователя (включая удаленные через everything)
            if self.instance is None:  #StrictMode: только при создании (POST)
                if target_user and Employee.everything.filter(user=target_user).exists():
                    raise serializers.ValidationError(
                        {"user": "No permission to create"}
                    )
                
            if user_role == 'EMPLOYEE' and self.instance:
                if self.instance.user != request.user:
                    raise serializers.ValidationError({
                        "detail": "Вы не можете редактировать чужой профиль."
                    })
        return attrs