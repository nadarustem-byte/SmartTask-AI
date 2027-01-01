
from rest_framework import serializers
from .models import Task, Project
from django.contrib.auth.models import User


class TaskSerializer(serializers.ModelSerializer):

    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False
    )

    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(),
        required=False,
        allow_null=True
    )

    def validate_project(self, value):
        request = self.context.get('request')

        if request and value:
            is_admin = request.user.groups.filter(
                name='Admin'
            ).exists()

            if not is_admin and value.manager != request.user:
                raise serializers.ValidationError(
                    "You can only assign tasks to your own projects."
                )

        return value

    class Meta:
        model = Task
        fields = '__all__'


class ProjectSerializer(serializers.ModelSerializer):

    manager = serializers.StringRelatedField(read_only=True)

    members = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(
            groups__name='Employee'
        ).distinct(),
        many=True,
        required=False
    )

    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = '__all__'
