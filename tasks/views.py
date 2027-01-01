
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination

from drf_spectacular.utils import extend_schema
from django.db.models import Q

from .models import Task, Project
from .serializers import TaskSerializer, ProjectSerializer
from .permissions import IsAdminOrManager, IsProjectUser


# =================================
# HELPER FUNCTIONS
# =================================

def is_admin(user):
    return user.groups.filter(name='Admin').exists()


def is_manager(user):
    return user.groups.filter(name='Manager').exists()


def is_employee(user):
    return user.groups.filter(name='Employee').exists()


# =================================
# PAGINATION
# =================================

class TaskPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


# =================================
# TASK LIST
# =================================

@extend_schema(
    methods=['POST'],
    request=TaskSerializer,
    responses={201: TaskSerializer}
)
@api_view(['GET', 'POST'])
@permission_classes([IsProjectUser])
def task_list(request):

    if request.method == 'GET':

        if is_admin(request.user):
            tasks = Task.objects.all()

        elif is_manager(request.user):
            tasks = Task.objects.filter(
                project__manager=request.user
            )

        else:
            tasks = Task.objects.filter(
                assigned_to=request.user
            )

        tasks = tasks.order_by('-created_at', '-id')

        search_query = request.query_params.get('search')

        if search_query:
            tasks = tasks.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        status_filter = request.query_params.get('status')

        if status_filter:
            tasks = tasks.filter(status=status_filter)

        paginator = TaskPagination()
        paginated_tasks = paginator.paginate_queryset(tasks, request)

        serializer = TaskSerializer(
            paginated_tasks,
            many=True
        )

        return paginator.get_paginated_response(serializer.data)

    if request.method == 'POST':

        if is_employee(request.user):
            return Response(
                {"error": "Employees cannot create tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = TaskSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():

            project = serializer.validated_data.get('project')
            assigned_user = serializer.validated_data.get(
                'assigned_to',
                request.user
            )

            # Check project ownership first
            if project and project.manager != request.user:
                return Response(
                    {
                        "error": "You can only assign tasks to your own projects."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check that the assigned user is a project member
            if project and not project.members.filter(
                id=assigned_user.id
            ).exists():
                return Response(
                    {
                        "error": "The assigned employee must be a member of this project."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            serializer.save(assigned_to=assigned_user)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# =================================
# TASK DETAIL
# =================================

@extend_schema(
    methods=['PUT', 'PATCH'],
    request=TaskSerializer,
    responses={200: TaskSerializer}
)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsProjectUser])
def task_detail(request, pk):

    if is_admin(request.user):
        tasks = Task.objects.all()

    elif is_manager(request.user):
        tasks = Task.objects.filter(
            project__manager=request.user
        )

    else:
        tasks = Task.objects.filter(
            assigned_to=request.user
        )

    try:
        task = tasks.get(pk=pk)

    except Task.DoesNotExist:
        return Response(
            {"error": "Task not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = TaskSerializer(task)
        return Response(serializer.data)

    if request.method == 'DELETE':

        if not (is_admin(request.user) or is_manager(request.user)):
            return Response(
                {"error": "Employees cannot delete tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    if request.method in ['PUT', 'PATCH']:

        serializer = TaskSerializer(
            task,
            data=request.data,
            partial=(request.method == 'PATCH'),
            context={'request': request}
        )

        if serializer.is_valid():

            project = serializer.validated_data.get(
                'project',
                task.project
            )

            assigned_user = serializer.validated_data.get(
                'assigned_to',
                task.assigned_to
            )

            # Manager must own the project
            if is_manager(request.user):
                if project and project.manager != request.user:
                    return Response(
                        {
                            "error": "You can only update tasks in your own projects."
                        },
                        status=status.HTTP_403_FORBIDDEN
                    )

            # Employee can update only their own assigned task
            if is_employee(request.user):
                if assigned_user != request.user:
                    return Response(
                        {
                            "error": "You can only update your own assigned tasks."
                        },
                        status=status.HTTP_403_FORBIDDEN
                    )

                if project and not project.members.filter(
                    id=request.user.id
                ).exists():
                    return Response(
                        {
                            "error": "You must be a member of this project."
                        },
                        status=status.HTTP_403_FORBIDDEN
                    )

            # Validate assigned employee membership
            if project and not project.members.filter(
                id=assigned_user.id
            ).exists():
                return Response(
                    {
                        "error": "The assigned employee must be a member of this project."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# =================================
# PROJECT LIST
# =================================

@extend_schema(
    methods=['POST'],
    request=ProjectSerializer,
    responses={201: ProjectSerializer}
)
@api_view(['GET', 'POST'])
@permission_classes([IsAdminOrManager])
def project_list(request):

    if request.method == 'GET':

        if is_admin(request.user):
            projects = Project.objects.all()
        else:
            projects = Project.objects.filter(
                manager=request.user
            )

        serializer = ProjectSerializer(
            projects,
            many=True
        )

        return Response(serializer.data)

    if request.method == 'POST':

        serializer = ProjectSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():

            members = serializer.validated_data.get(
                'members',
                []
            )

            for member in members:
                if not member.groups.filter(
                    name='Employee'
                ).exists():
                    return Response(
                        {
                            "error": "Only employees can be project members."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            project = serializer.save(manager=request.user)

            return Response(
                ProjectSerializer(project).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# =================================
# PROJECT DETAIL
# =================================

@extend_schema(
    methods=['PUT', 'PATCH'],
    request=ProjectSerializer,
    responses={200: ProjectSerializer}
)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAdminOrManager])
def project_detail(request, pk):

    if is_admin(request.user):
        projects = Project.objects.all()
    else:
        projects = Project.objects.filter(
            manager=request.user
        )

    try:
        project = projects.get(pk=pk)

    except Project.DoesNotExist:
        return Response(
            {"error": "Project not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = ProjectSerializer(project)
        return Response(serializer.data)

    if request.method in ['PUT', 'PATCH']:

        serializer = ProjectSerializer(
            project,
            data=request.data,
            partial=(request.method == 'PATCH'),
            context={'request': request}
        )

        if serializer.is_valid():

            members = serializer.validated_data.get(
                'members',
                list(project.members.all())
            )

            for member in members:
                if not member.groups.filter(
                    name='Employee'
                ).exists():
                    return Response(
                        {
                            "error": "Only employees can be project members."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    if request.method == 'DELETE':
        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
