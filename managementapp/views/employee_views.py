from ..serializers.employee_serializer import Employee,EmployeeSerializer
from rest_framework import generics,permissions,filters
from ..permissions.employee_permissions import IsAdminOrEmployee,IsEmployeeOrAdmin
from django_filters.rest_framework import DjangoFilterBackend


class EmloyeeListCreateAPI(generics.ListCreateAPIView):
    serializer_class = EmployeeSerializer
    permission_classes = [permissions.IsAuthenticated,IsAdminOrEmployee]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter,filters.OrderingFilter]
    filterset_fields = ['is_deleted']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'position','skills__name']
    
    
    def get_queryset(self):
        if self.request.user.role == 'ADMIN':
            return Employee.everything.select_related('user').prefetch_related('skills')
        return Employee.objects.select_related('user').prefetch_related('skills')


class EmployeeDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.select_related('user').prefetch_related('skills')
    serializer_class = EmployeeSerializer
    permission_classes = [permissions.IsAuthenticated,IsEmployeeOrAdmin]

    def perform_destroy(self, instance):
        instance.delete()


    