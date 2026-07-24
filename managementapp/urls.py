from .views import employee_views,leave_views
from rest_framework.urls import path


urlpatterns = [
    path('employee/',employee_views.EmloyeeListCreateAPI.as_view(),name='employee-list-create'),
    path('employee/<int:pk>/',employee_views.EmployeeDetailAPI.as_view(),name='employee-detail'),

    path('leave/',leave_views.LeaveListCreateAPI.as_view(),name='leave-list-create'),
    path('leave/<int:pk>/',leave_views.LeaveDetailAPI.as_view(),name='leave-detail'),





]