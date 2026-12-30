

from rest_framework import serializers
from .models import Task, Project


class TaskSerializer(serializers.ModelSerializer):

    assigned_to = serializers.StringRelatedField(read_only=True)

    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(),
        required=False,
        allow_null=True
    )

    def validate_project(self, value):
        request = self.context.get('request')

        if request and value and value.manager != request.user:
            raise serializers.ValidationError(
                "You can only assign tasks to your own projects."
            )

        return value

    class Meta:
        model = Task
        fields = '__all__'


class ProjectSerializer(serializers.ModelSerializer):

    manager = serializers.StringRelatedField(read_only=True)

    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = '__all__'
