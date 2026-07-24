from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ('email', 'password', 'first_name', 
                  'last_name','role'
                  )
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
    

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError('At least 8 letters.')
        return value
    
    def validate_first_name(self,value):
        if not value.strip():
            raise serializers.ValidationError('Required field.')
        return value
    
    def validate_last_name(self,value):
        if not value.strip():
            raise serializers.ValidationError('Required field.')
        return value
        
