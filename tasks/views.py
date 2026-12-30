
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination

from drf_spectacular.utils import extend_schema

from django.db.models import Q

from .models import Task, Project
from .serializers import TaskSerializer, ProjectSerializer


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
@permission_classes([IsAuthenticated])
def task_list(request):

    if request.method == 'GET':

        tasks = Task.objects.filter(
            assigned_to=request.user
        )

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

        paginated_tasks = paginator.paginate_queryset(
            tasks,
            request
        )

        serializer = TaskSerializer(
            paginated_tasks,
            many=True
        )

        return paginator.get_paginated_response(serializer.data)

    elif request.method == 'POST':

        serializer = TaskSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():

            serializer.save(assigned_to=request.user)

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
@permission_classes([IsAuthenticated])
def task_detail(request, pk):

    try:
        task = Task.objects.get(
            pk=pk,
            assigned_to=request.user
        )

    except Task.DoesNotExist:
        return Response(
            {"error": "Task not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':

        serializer = TaskSerializer(task)

        return Response(serializer.data)

    elif request.method == 'PUT':

        serializer = TaskSerializer(
            task,
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'PATCH':

        serializer = TaskSerializer(
            task,
            data=request.data,
            partial=True,
            context={'request': request}
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'DELETE':

        task.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


# =================================
# PROJECT LIST
# =================================

@extend_schema(
    methods=['POST'],
    request=ProjectSerializer,
    responses={201: ProjectSerializer}
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def project_list(request):

    if request.method == 'GET':

        projects = Project.objects.filter(
            manager=request.user
        )

        serializer = ProjectSerializer(
            projects,
            many=True
        )

        return Response(serializer.data)

    elif request.method == 'POST':

        serializer = ProjectSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save(manager=request.user)

            return Response(
                serializer.data,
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
@permission_classes([IsAuthenticated])
def project_detail(request, pk):

    try:
        project = Project.objects.get(
            pk=pk,
            manager=request.user
        )

    except Project.DoesNotExist:
        return Response(
            {"error": "Project not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':

        serializer = ProjectSerializer(project)

        return Response(serializer.data)

    elif request.method == 'PUT':

        serializer = ProjectSerializer(
            project,
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'PATCH':

        serializer = ProjectSerializer(
            project,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'DELETE':

        project.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)
