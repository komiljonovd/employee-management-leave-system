from rest_framework import permissions

class IsAdminOrEmployee(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method == 'POST':
            return request.user.role in ['ADMIN','EMPLOYEE']

        if request.user.role in ['ADMIN','HR','EMPLOYEE']:
            return request.method in permissions.SAFE_METHODS        
        
        return False
        
class IsEmployeeOrAdminHR(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if request.user.role == 'HR':
            return request.method in ['GET','PUT','PATCH']
        
        if request.user.role == 'EMPLOYEE':
            return obj.employee.user == request.user
        
        return False