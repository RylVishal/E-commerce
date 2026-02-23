from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    conform_password = serializers.CharField(write_only=true)
class Meta:
    model = User
    fields = ['username', 'email', 'password', 'confirm_password']

def validate(self, data):
    if data['password'] != data['confirm_password']:
        raise semailerializers.ValidationError("Password do not match")
    return data

def create(self, validated_data):
    validated_data.pop('confirm_password')
    return User.objects.create(**validated_data)