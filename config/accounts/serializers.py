from rest_framework import serializers
from .models import User, ShiftCode

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'restaurant')

class ShiftCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShiftCode
        fields = ('code', 'user', 'expires_at')
        read_only_fields = ('code', 'expires_at')

class GenerateShiftCodeSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES)

class ShiftCodeLoginSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=6)
