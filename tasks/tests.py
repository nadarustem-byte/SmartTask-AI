
from django.test import TestCase
from django.contrib.auth.models import User, Group
from rest_framework.test import APIClient

from .models import Task, Project


class TaskAuthenticationTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Create Groups
        self.admin_group = Group.objects.create(name='Admin')
        self.manager_group = Group.objects.create(name='Manager')
        self.employee_group = Group.objects.create(name='Employee')

        # Create Users
        self.nada = User.objects.create_user(
            username='nada',
            password='NadaTest123!'
        )
        self.nada.groups.add(self.admin_group)

        self.ahmed = User.objects.create_user(
            username='ahmed',
            password='AhmedTest123!'
        )
        self.ahmed.groups.add(self.manager_group)

        self.mohamed = User.objects.create_user(
            username='mohamed',
            password='MohamedTest123!'
        )
        self.mohamed.groups.add(self.employee_group)

        # Create Projects
        self.nada_project = Project.objects.create(
            name='Nada Project',
            manager=self.nada
        )

        self.ahmed_project = Project.objects.create(
            name='Ahmed Project',
            manager=self.ahmed
        )

        # Create Tasks
        self.mohamed_task = Task.objects.create(
            title='Mohamed Private Task',
            description='Private task for Mohamed',
            status='pending',
            assigned_to=self.mohamed
        )

        self.nada_task = Task.objects.create(
            title='Nada Task',
            status='pending',
            project=self.nada_project,
            assigned_to=self.nada
        )

        self.ahmed_task = Task.objects.create(
            title='Ahmed Task',
            status='pending',
            project=self.ahmed_project,
            assigned_to=self.ahmed
        )

    # =================================
    # ORIGINAL TASK TESTS
    # =================================

    def test_search_tasks_by_title(self):
        Task.objects.create(
            title='Design Homepage',
            description='Website design',
            status='pending',
            assigned_to=self.nada
        )

        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            '/api/tasks/?search=Design'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['title'],
            'Design Homepage'
        )

    def test_task_pagination(self):
        for i in range(6):
            Task.objects.create(
                title=f'Test Task {i}',
                status='pending',
                assigned_to=self.nada
            )

        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            '/api/tasks/?page_size=2'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 9)
        self.assertEqual(len(response.data['results']), 2)
        self.assertIsNotNone(response.data['next'])

    def test_filter_tasks_by_status(self):
        Task.objects.create(
            title='Pending Task',
            status='pending',
            assigned_to=self.nada
        )

        Task.objects.create(
            title='Completed Task',
            status='completed',
            assigned_to=self.nada
        )

        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            '/api/tasks/?status=completed'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['status'],
            'completed'
        )

    def test_user_cannot_assign_task_to_another_users_project(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Unauthorized Task',
                'description': 'Testing project ownership',
                'status': 'pending',
                'project': self.ahmed_project.id
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            'You can only assign tasks to your own projects.',
            str(response.data)
        )

    def test_unauthenticated_user_cannot_access_tasks(self):
        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 403)

    def test_authenticated_user_can_access_tasks(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)

    def test_user_cannot_see_another_users_tasks(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['title'],
            'Mohamed Private Task'
        )

    def test_user_cannot_access_another_users_task_details(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.get(
            f'/api/tasks/{self.nada_task.id}/'
        )

        self.assertEqual(response.status_code, 404)

    # =================================
    # ADMIN ROLE TESTS
    # =================================

    def test_admin_can_see_all_projects(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.get('/api/projects/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

    def test_admin_can_see_all_tasks(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 3)

    # =================================
    # MANAGER ROLE TESTS
    # =================================

    def test_manager_can_see_own_projects_only(self):
        self.client.force_authenticate(user=self.ahmed)

        response = self.client.get('/api/projects/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['name'],
            'Ahmed Project'
        )

    def test_manager_cannot_access_other_manager_project(self):
        self.client.force_authenticate(user=self.ahmed)

        response = self.client.get(
            f'/api/projects/{self.nada_project.id}/'
        )

        self.assertEqual(response.status_code, 404)

    def test_manager_can_create_project(self):
        self.client.force_authenticate(user=self.ahmed)

        response = self.client.post(
            '/api/projects/',
            {
                'name': 'New Ahmed Project',
                'description': 'Manager test'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

    def test_manager_can_see_own_project_tasks(self):
        self.client.force_authenticate(user=self.ahmed)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['title'],
            'Ahmed Task'
        )

    # =================================
    # EMPLOYEE ROLE TESTS
    # =================================

    def test_employee_can_see_own_tasks_only(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['title'],
            'Mohamed Private Task'
        )

    def test_employee_cannot_access_projects(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.get('/api/projects/')

        self.assertEqual(response.status_code, 403)

    def test_employee_cannot_create_project(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.post(
            '/api/projects/',
            {
                'name': 'Employee Project',
                'description': 'Not allowed'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 403)

    def test_employee_cannot_create_task(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Employee Task',
                'status': 'pending'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 403)

    def test_employee_cannot_delete_task(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.delete(
            f'/api/tasks/{self.mohamed_task.id}/'
        )

        self.assertEqual(response.status_code, 403)

    def test_employee_can_update_own_task(self):
        self.client.force_authenticate(user=self.mohamed)

        response = self.client.patch(
            f'/api/tasks/{self.mohamed_task.id}/',
            {'status': 'completed'},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'completed')
