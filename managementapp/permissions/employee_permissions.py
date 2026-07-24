from rest_framework import permissions

class IsAdminOrEmployee(permissions.BasePermission):
    def has_permission(self, request, view):
        
        if request.method  == 'POST':
            return request.user.role in ['ADMIN','EMPLOYEE']
        if request.user.role in ['ADMIN','HR','EMPLOYEE']:
            return request.method in permissions.SAFE_METHODS
        

class IsEmployeeOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):

        if request.user.role == 'ADMIN':
            return True
        if request.user.role == 'HR':
            return request.method in permissions.SAFE_METHODS
        if request.user.role == 'EMPLOYEE':
            return obj.user == request.user
        
        return False
        
            