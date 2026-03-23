from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')


class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)

    class Meta:
        model = Project
        fields = ('id', 'title', 'owner', 'created_at')
        read_only_fields = ('owner', 'created_at')

    def validate_title(self, value):
        """Validate that title is not empty"""
        if not value or not value.strip():
            raise serializers.ValidationError('Title cannot be empty.')
        return value


class TaskSerializer(serializers.ModelSerializer):
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='assigned_to',
        write_only=True,
        required=False
    )

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'description', 'status', 'priority',
            'project', 'assigned_to', 'assigned_to_id', 'created_at'
        )
        read_only_fields = ('created_at',)

    def validate_title(self, value):
        """Validate that title is not empty"""
        if not value or not value.strip():
            raise serializers.ValidationError('Title cannot be empty.')
        return value

    def validate(self, data):
        """Validation: cannot create task with done status and high priority"""
        status = data.get('status')
        priority = data.get('priority')

        if status == 'done' and priority == 'high':
            raise serializers.ValidationError(
                'Cannot create a task with done status and high priority.'
            )
        return data
