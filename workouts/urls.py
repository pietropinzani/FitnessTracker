from django.urls import path

from . import views

app_name = 'workouts'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),

    path('workouts/', views.WorkoutListView.as_view(), name='workout-list'),
    path('workouts/new/', views.WorkoutCreateView.as_view(), name='workout-create'),
    path('workouts/<int:pk>/', views.WorkoutDetailView.as_view(), name='workout-detail'),
    path('workouts/<int:pk>/edit/', views.WorkoutUpdateView.as_view(), name='workout-update'),
    path('workouts/<int:pk>/delete/', views.WorkoutDeleteView.as_view(), name='workout-delete'),

    path('goals/', views.GoalListView.as_view(), name='goal-list'),
    path('goals/new/', views.GoalCreateView.as_view(), name='goal-create'),
    path('goals/<int:pk>/edit/', views.GoalUpdateView.as_view(), name='goal-update'),
    path('goals/<int:pk>/delete/', views.GoalDeleteView.as_view(), name='goal-delete'),
    path('goals/<int:pk>/status/<str:status>/', views.GoalMarkStatusView.as_view(), name='goal-mark-status'),

    path('progress/', views.ProgressListView.as_view(), name='progress-list'),
    path('progress/new/', views.ProgressCreateView.as_view(), name='progress-create'),
    path('progress/<int:pk>/delete/', views.ProgressDeleteView.as_view(), name='progress-delete'),

    path('coach/', views.CoachDashboardView.as_view(), name='coach-dashboard'),
    path('coach/athletes/<int:athlete_id>/', views.AthleteDetailView.as_view(), name='athlete-detail'),
    path('coach/athletes/<int:athlete_id>/goals/new/', views.CoachGoalCreateView.as_view(), name='coach-goal-create'),
]
