from ..serializers.leave_serializer import LeaveRequest,LeaveSerializer
from rest_framework import generics,permissions,filters
from ..permissions.leave_permissions import IsAdminOrEmployee,IsEmployeeOrAdminHR
from django_filters.rest_framework import DjangoFilterBackend

class LeaveListCreateAPI(generics.ListCreateAPIView):
    serializer_class = LeaveSerializer
    permission_classes = [permissions.IsAuthenticated,IsAdminOrEmployee]
    filter_backends = [filters.SearchFilter,DjangoFilterBackend]
    search_fields = ['comment','user__first_name','user__last_name']
    filterset_fields = ['status']

    def get_queryset(self):
        user = self.request.user
        role = getattr(user, 'role', None)

        if role in ['ADMIN', 'HR']:
            return LeaveRequest.objects.select_related('employee__user').all()
        
        return LeaveRequest.objects.select_related('employee__user').filter(employee__user=user)



class LeaveDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = LeaveRequest.objects.select_related('employee__user')
    serializer_class = LeaveSerializer
    permission_classes = [permissions.IsAuthenticated,IsEmployeeOrAdminHR]

