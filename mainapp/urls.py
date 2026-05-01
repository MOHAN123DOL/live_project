from django.urls import path
from .views import DashboardView , UpdateCompanyStatusView  , AdminCompanyListView , UserListView , UserStatusUpdateView , UserStatsView

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('company/', AdminCompanyListView.as_view(), name='dashboardlist'),
    path('company/<int:pk>/status/', UpdateCompanyStatusView.as_view()),
    path('api/users/',                  UserListView.as_view(),         name='user-list'),
    path('api/users/status/',            UserStatsView.as_view(),        name='user-stats'),
    path('api/users/<int:pk>/status/',  UserStatusUpdateView.as_view(), name='user-status-update'),
    
]
