from rest_framework import serializers
from .models import User, EstudianteModel

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email','password','role']
    
    def create(self,validated_data):
        return User.objects.create_user(
            email = validated_data['email'],
            password = validated_data['password'],
            role = validated_data.get('role')
        )


class EstudianteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EstudianteModel
        fields = '__all__'