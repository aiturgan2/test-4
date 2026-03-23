from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import GenericAPIView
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
        projects = Project.objects.filter(owner=request.user)
        serializer = ProjectSerializer(projects, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Create new project - POST /projects/"""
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


# ============== CLASS-BASED VIEWS WITH MIXINS (Point 4) ==============

class TaskListCreateMixinView(mixins.ListModelMixin, mixins.CreateModelMixin, GenericAPIView):
    """
    GET /api/cbv/tasks/ - list user's tasks
    POST /api/cbv/tasks/ - create task (auto-assign to current user)
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """User sees only their own tasks (Point 5)"""
        return Task.objects.filter(assigned_to=self.request.user)

    def perform_create(self, serializer):
        """Auto-assign to current user (Point 5)"""
        serializer.save(assigned_to=self.request.user)

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)


class TaskDetailMixinView(mixins.RetrieveModelMixin, mixins.UpdateModelMixin, 
                         mixins.DestroyModelMixin, GenericAPIView):
    """
    GET /api/cbv/tasks/{id}/ - retrieve task
    PUT /api/cbv/tasks/{id}/ - update task
    DELETE /api/cbv/tasks/{id}/ - delete task
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """User sees only their own tasks"""
        return Task.objects.filter(assigned_to=self.request.user)

    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)

    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)


# ============== NESTED URL: PROJECT TASKS (Point 6) ==============

class ProjectTasksView(mixins.ListModelMixin, GenericAPIView):
    """
    GET /api/projects/{project_id}/tasks/ - list tasks of specific project
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Get tasks for specific project"""
        project_id = self.kwargs.get('project_id')
        return Task.objects.filter(project_id=project_id)

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)


# ============== VIEWSETS AND ROUTERS (Point 7) ==============

class ProjectViewSet(viewsets.ModelViewSet):
    """
    Complete CRUD for Project using ModelViewSet
    GET /api/projects/ - list
    POST /api/projects/ - create
    GET /api/projects/{id}/ - retrieve
    PUT /api/projects/{id}/ - update
    DELETE /api/projects/{id}/ - delete
    """
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """User sees only their own projects"""
        return Project.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        """Auto-assign owner to current user"""
        serializer.save(owner=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    """
    Complete CRUD for Task using ModelViewSet
    GET /api/tasks/ - list user's tasks
    POST /api/tasks/ - create task
    GET /api/tasks/{id}/ - retrieve task
    PUT /api/tasks/{id}/ - update task
    DELETE /api/tasks/{id}/ - delete task
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """User sees only their own tasks (Point 5)"""
        return Task.objects.filter(assigned_to=self.request.user)

    def perform_create(self, serializer):
        """Auto-assign to current user (Point 5)"""
        serializer.save(assigned_to=self.request.user)
