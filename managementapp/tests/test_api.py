from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from ..models import Employee
from ..models import LeaveRequest, LeaveStatus

User = get_user_model()


class VersionedAPITestCase(APITestCase):
    def setUp(self):
        self.version = 'v1'

        self.admin_user = User.objects.create_user(
            email="admin@example.com", password="password123", role="ADMIN", first_name="Admin", last_name="User"
        )
        self.hr_user = User.objects.create_user(
            email="hr@example.com", password="password123", role="HR", first_name="HR", last_name="User"
        )
        self.employee_user = User.objects.create_user(
            email="employee@example.com", password="password123", role="EMPLOYEE", first_name="Emp", last_name="User"
        )

        self.employee_profile = Employee.objects.create(
            user=self.employee_user, position="Developer"
        )

    def test_user_registration(self):
        url = reverse('register', kwargs={'version': self.version})
        data = {
            "email": "newbie@example.com",
            "password": "securepassword123",
            "first_name": "New",
            "last_name": "User"
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_token_obtain_pair(self):
        url = reverse('token_obtain_pair', kwargs={'version': self.version})
        data = {
            "email": "employee@example.com",
            "password": "password123"
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_employee_list_create(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('employee-list-create', kwargs={'version': self.version})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employee_detail(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('employee-detail', kwargs={'version': self.version, 'pk': self.employee_profile.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["position"], "Developer")

    def test_leave_request_create_by_employee(self):
        employee_obj, _ = Employee.objects.get_or_create(
            user=self.employee_user, 
            defaults={"position": "Developer"}
        )

        self.client.force_authenticate(user=self.employee_user)
        url = reverse('leave-list-create', kwargs={'version': self.version})
        
        data = {
            "employee": employee_obj.id,  
            "start_date": "2030-10-01",
            "end_date": "2030-10-10",
            "comment": "Annual vacation"  
        }
        
        response = self.client.post(url, data, format="json")
        
        if response.status_code != status.HTTP_201_CREATED:
            print("DEBUG SERIALIZER ERRORS:", response.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_hr_cannot_create_leave_request(self):
        self.client.force_authenticate(user=self.hr_user)
        url = reverse('leave-list-create', kwargs={'version': self.version})
        data = {
            "start_date": "2026-10-01",
            "end_date": "2026-10-10",
            "reason": "HR trial"
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_hr_can_update_leave_status(self):
        leave_req = LeaveRequest.objects.create(
            employee=self.employee_profile,
            start_date="2026-11-01",
            end_date="2026-11-05",
            status=LeaveStatus.PENDING
        )
        self.client.force_authenticate(user=self.hr_user)
        url = reverse('leave-detail', kwargs={'version': self.version, 'pk': leave_req.id})
        
        data = {"status": LeaveStatus.APPROVED}
        response = self.client.patch(url, data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        leave_req.refresh_from_db()
        self.assertEqual(leave_req.status, LeaveStatus.APPROVED)