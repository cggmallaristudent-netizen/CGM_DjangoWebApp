from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from .models import Program, Student


class StudentListTests(TestCase):
    def setUp(self):
        self.program = Program.objects.create(name='BSIT')
        for i in range(3):
            Student.objects.create(full_name=f'Student {i + 1}', program=self.program, year_level=i + 1)

    def test_student_list_page_renders(self):
        response = self.client.get('/students/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Student 1')

    def test_optimized_student_list_page_renders(self):
        response = self.client.get('/students/optimized/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Optimized Student List')


class StudentAdminAuthorizationTests(TestCase):
    def setUp(self):
        self.program = Program.objects.create(name='BSIT')
        self.student = Student.objects.create(
            full_name='Test Student',
            program=self.program,
            year_level=1,
        )
        self.superuser = User.objects.create_superuser(
            username='admin-test',
            email='admin@example.test',
            password='test-password',
        )
        self.staff = User.objects.create_user(
            username='staff-test',
            password='test-password',
            is_staff=True,
        )

    def test_superuser_can_open_student_admin(self):
        self.client.force_login(self.superuser)
        response = self.client.get(reverse('admin:home_student_changelist'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Student')

    def test_staff_without_permissions_cannot_open_student_admin(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('admin:home_student_changelist'))
        self.assertEqual(response.status_code, 403)

    def test_staff_view_permission_allows_view_but_not_delete(self):
        view_permission = Permission.objects.get(
            codename='view_student',
            content_type__app_label='home',
        )
        self.staff.user_permissions.add(view_permission)

        self.client.force_login(self.staff)
        list_response = self.client.get(reverse('admin:home_student_changelist'))
        change_response = self.client.get(
            reverse('admin:home_student_change', args=[self.student.pk])
        )
        delete_response = self.client.get(
            reverse('admin:home_student_delete', args=[self.student.pk])
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(change_response.status_code, 200)
        self.assertEqual(delete_response.status_code, 403)

    def test_negative_year_level_is_rejected_by_admin_form(self):
        self.client.force_login(self.superuser)
        add_url = reverse('admin:home_student_add')
        response = self.client.post(
            add_url,
            {
                'full_name': 'Invalid Test Student',
                'program': str(self.program.pk),
                'year_level': '-1',
                '_save': 'Save',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ensure this value is greater than or equal to 0.')
