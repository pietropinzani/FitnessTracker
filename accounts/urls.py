from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.ProfileUpdateView.as_view(), name='profile-edit'),

    path('coaches/', views.CoachListView.as_view(), name='coach-list'),
    path('coaches/<int:coach_id>/request/', views.CoachRequestCreateView.as_view(), name='coach-request-create'),
    path('coaches/requests/<int:pk>/withdraw/', views.CoachRequestWithdrawView.as_view(), name='coach-request-withdraw'),
    path('coach-requests/', views.CoachRequestInboxView.as_view(), name='coach-request-inbox'),
    path('coach-requests/<int:pk>/<str:action>/', views.CoachRequestRespondView.as_view(), name='coach-request-respond'),
    path('coaches/athletes/<int:athlete_id>/remove/', views.RemoveAthleteView.as_view(), name='remove-athlete'),
    path('coaches/remove/', views.RemoveCoachView.as_view(), name='remove-coach'),
]
