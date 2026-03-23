from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Project, Task
from .serializers import ProjectSerializer, TaskSerializer


class ProjectListCreateView(APIView):
    """
    GET /projects/ - list projects
    POST /projects/ - create project
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get list of projects - GET /projects/"""
        # Using query_params if needed
        projects = Project.objects.filter(owner=request.user)
        serializer = ProjectSerializer(projects, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Create new project - POST /projects/"""
        # Using request.data
        serializer = ProjectSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProjectDetailView(APIView):
    """
    GET /projects/{id}/ - retrieve project
    PUT /projects/{id}/ - update project
    DELETE /projects/{id}/ - delete project
    """
    permission_classes = [IsAuthenticated]

    def get_project(self, pk, request):
        """Helper to get project and check ownership"""
        try:
            project = Project.objects.get(pk=pk)
            if project.owner != request.user:
                return None
            return project
        except Project.DoesNotExist:
            return None

    def get(self, request, pk):
        """Get project details"""
        project = self.get_project(pk, request)
        if project is None:
            return Response(
                {'error': 'Project not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProjectSerializer(project)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        """Update project"""
        project = self.get_project(pk, request)
        if project is None:
            return Response(
                {'error': 'Project not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProjectSerializer(project, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        """Delete project"""
        project = self.get_project(pk, request)
        if project is None:
            return Response(
                {'error': 'Project not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskListCreateView(APIView):
    """
    GET /tasks/ - list tasks
    POST /tasks/ - create task
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get list of tasks"""
        tasks = Task.objects.all()
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Create new task"""
        serializer = TaskSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TaskDetailView(APIView):
    """
    GET /tasks/{id}/ - retrieve task
    PUT /tasks/{id}/ - update task
    DELETE /tasks/{id}/ - delete task
    """
    permission_classes = [IsAuthenticated]

    def get_task(self, pk):
        """Helper to get task"""
        try:
            return Task.objects.get(pk=pk)
        except Task.DoesNotExist:
            return None

    def get(self, request, pk):
        """Get task details"""
        task = self.get_task(pk)
        if task is None:
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = TaskSerializer(task)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        """Update task"""
        task = self.get_task(pk)
        if task is None:
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = TaskSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        """Delete task"""
        task = self.get_task(pk)
        if task is None:
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
