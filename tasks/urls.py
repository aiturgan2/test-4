from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProjectListCreateView, ProjectDetailView,
    TaskListCreateView, TaskDetailView,
    TaskListCreateMixinView, TaskDetailMixinView,
    ProjectTasksView,
    ProjectViewSet, TaskViewSet
)

# Create router for ViewSets (Point 7)
router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project-viewset')
router.register(r'tasks', TaskViewSet, basename='task-viewset')

app_name = 'tasks'

urlpatterns = [
    # ViewSets with Router (Point 7)
    path('', include(router.urls)),

    # FBV: Projects
    path('fbv/projects/', ProjectListCreateView.as_view(), name='fbv_project_list'),
    path('fbv/projects/<int:pk>/', ProjectDetailView.as_view(), name='fbv_project_detail'),

    # FBV: Tasks
    path('fbv/tasks/', TaskListCreateView.as_view(), name='fbv_task_list'),
    path('fbv/tasks/<int:pk>/', TaskDetailView.as_view(), name='fbv_task_detail'),

    # CBV with Mixins: Tasks (Point 4)
    path('cbv/tasks/', TaskListCreateMixinView.as_view(), name='cbv_task_list'),
    path('cbv/tasks/<int:pk>/', TaskDetailMixinView.as_view(), name='cbv_task_detail'),

    # Nested URL: Project Tasks (Point 6)
    path('projects/<int:project_id>/tasks/', ProjectTasksView.as_view(), name='project_tasks'),
]
